-- SQLite 3.37+，设计验证用。站点单写，生产迁移需补充权限、审计及现场映射。
PRAGMA foreign_keys=ON;
PRAGMA recursive_triggers=ON;
BEGIN;
CREATE TABLE object_ref(digest TEXT PRIMARY KEY CHECK(length(digest)=64 AND digest NOT GLOB '*[^0-9a-f]*'), bytes INTEGER NOT NULL CHECK(bytes>=0), media TEXT NOT NULL, parent TEXT REFERENCES object_ref, stored_utc TEXT NOT NULL) STRICT;
CREATE TABLE revision(id TEXT PRIMARY KEY, family TEXT NOT NULL, kind TEXT NOT NULL, rev INTEGER NOT NULL CHECK(rev>0), manifest TEXT NOT NULL REFERENCES object_ref, created_by TEXT NOT NULL, created_utc TEXT NOT NULL, UNIQUE(family,kind,rev)) STRICT;
CREATE TABLE revision_event(id TEXT PRIMARY KEY, revision_id TEXT NOT NULL REFERENCES revision, version INTEGER NOT NULL, state TEXT NOT NULL, actor TEXT NOT NULL, evidence TEXT REFERENCES object_ref, at_utc TEXT NOT NULL, UNIQUE(revision_id,version)) STRICT;
CREATE TABLE work_order(id TEXT PRIMARY KEY, site TEXT NOT NULL,line TEXT NOT NULL, order_no TEXT NOT NULL, lot TEXT NOT NULL, product TEXT NOT NULL REFERENCES revision, qty INTEGER NOT NULL CHECK(qty>0), state TEXT NOT NULL, version INTEGER NOT NULL, UNIQUE(site,line,order_no,lot)) STRICT;
CREATE TABLE passage(id TEXT PRIMARY KEY, station TEXT NOT NULL,lane TEXT NOT NULL, physical_id TEXT NOT NULL, panel_code TEXT, order_id TEXT NOT NULL REFERENCES work_order, entered_utc TEXT NOT NULL) STRICT;
CREATE INDEX ix_panel ON passage(panel_code,entered_utc);
CREATE TABLE panel_unit(passage_id TEXT NOT NULL REFERENCES passage,unit_key TEXT NOT NULL,unit_code TEXT,PRIMARY KEY(passage_id,unit_key)) STRICT;
CREATE INDEX ix_unit_code ON panel_unit(unit_code);
CREATE TABLE run(id TEXT PRIMARY KEY, passage_id TEXT NOT NULL REFERENCES passage, parent TEXT REFERENCES run, mode TEXT NOT NULL CHECK(mode IN ('Live','Replay','Simulation')), purpose TEXT NOT NULL CHECK(purpose IN ('Production','Qualification','Service') AND (purpose!='Production' OR mode='Live')), recipe TEXT NOT NULL REFERENCES revision, calibration TEXT NOT NULL REFERENCES revision, snapshot TEXT NOT NULL REFERENCES object_ref, started_utc TEXT NOT NULL, CHECK(parent IS NULL OR parent<>id)) STRICT;
CREATE INDEX ix_run_passage ON run(passage_id,started_utc);
CREATE TABLE run_step(run_id TEXT NOT NULL REFERENCES run,seq INTEGER NOT NULL,state TEXT NOT NULL, at_utc TEXT NOT NULL,detail TEXT,PRIMARY KEY(run_id,seq)) STRICT;
CREATE TABLE frame(run_id TEXT NOT NULL REFERENCES run,slot TEXT NOT NULL,raw TEXT NOT NULL REFERENCES object_ref,meta TEXT NOT NULL REFERENCES object_ref,PRIMARY KEY(run_id,slot)) STRICT;
CREATE TABLE result(run_id TEXT PRIMARY KEY REFERENCES run,state TEXT NOT NULL CHECK(state IN ('Completed','Incomplete','Failed')), verdict TEXT CHECK(verdict IN ('OK','NG','Uncertain','NotObservable')), report TEXT REFERENCES object_ref, reason TEXT, at_utc TEXT NOT NULL,
CHECK((state='Completed' AND verdict IS NOT NULL AND report IS NOT NULL) OR (state!='Completed' AND verdict IS NULL AND reason IS NOT NULL))) STRICT;
-- target 为单目标 checkId 或 D10 归并后的 (checkId, instanceKey) 规范编码。光源、视角和规则别名不产生新目标。
CREATE TABLE finding(id TEXT PRIMARY KEY,run_id TEXT NOT NULL REFERENCES result(run_id),target TEXT NOT NULL CHECK(length(trim(target))>0),rule_id TEXT NOT NULL, severity TEXT NOT NULL, evidence TEXT NOT NULL REFERENCES object_ref,required_review INTEGER NOT NULL CHECK(required_review IN (0,1)),UNIQUE(run_id,id),UNIQUE(run_id,target)) STRICT;
CREATE TABLE measurement(run_id TEXT NOT NULL REFERENCES result(run_id),target TEXT NOT NULL,metric TEXT NOT NULL,unit TEXT NOT NULL,value REAL,quality TEXT NOT NULL,reason TEXT,trace TEXT NOT NULL REFERENCES object_ref,PRIMARY KEY(run_id,target,metric),CHECK((quality='Valid' AND value IS NOT NULL) OR (quality<>'Valid' AND value IS NULL AND reason IS NOT NULL))) STRICT;
CREATE TABLE review_head(run_id TEXT PRIMARY KEY REFERENCES result(run_id),version INTEGER NOT NULL DEFAULT 0 CHECK(version>=0),owner TEXT,lease TEXT,expires_utc TEXT,epoch TEXT,status TEXT NOT NULL CHECK(status IN ('Pending','Claimed','Submitted','Conflict')),
 CHECK((status='Claimed' AND length(trim(coalesce(owner,'')))>0 AND length(trim(coalesce(lease,'')))>0 AND length(trim(coalesce(epoch,'')))>0 AND expires_utc IS NOT NULL)
    OR (status<>'Claimed' AND owner IS NULL AND lease IS NULL AND expires_utc IS NULL AND epoch IS NULL))) STRICT;
CREATE TRIGGER claim_guard BEFORE UPDATE ON review_head WHEN NEW.status='Claimed' AND
 (OLD.status NOT IN ('Pending','Claimed') OR (OLD.status='Claimed' AND
   (NEW.owner IS NOT OLD.owner OR NEW.lease IS NOT OLD.lease OR NEW.epoch IS NOT OLD.epoch)))
 BEGIN SELECT RAISE(ABORT,'release old lease first'); END;
CREATE TABLE review_event(id TEXT PRIMARY KEY,run_id TEXT NOT NULL REFERENCES review_head,version INTEGER NOT NULL,command_id TEXT NOT NULL UNIQUE,actor TEXT NOT NULL,decision TEXT NOT NULL CHECK(decision IN ('Accept','Reject','Hold','Rework','Escalate')),reason TEXT NOT NULL CHECK(length(trim(reason))>0),at_utc TEXT NOT NULL,payload TEXT NOT NULL REFERENCES object_ref,UNIQUE(run_id,version),UNIQUE(run_id,id)) STRICT;
CREATE TABLE review_item(run_id TEXT NOT NULL,event_id TEXT NOT NULL,finding_id TEXT NOT NULL,decision TEXT NOT NULL CHECK(decision IN ('Accept','Reject','Hold','Rework','Escalate')),PRIMARY KEY(event_id,finding_id),FOREIGN KEY(run_id,event_id) REFERENCES review_event(run_id,id),FOREIGN KEY(run_id,finding_id) REFERENCES finding(run_id,id)) STRICT;
-- 业务许可由 P06 在同一事务核实最新处置、实物和下游状态后签发。数据库不推断审批。
CREATE TABLE pass_permit(action_id TEXT PRIMARY KEY,run_id TEXT NOT NULL REFERENCES result(run_id),review_version INTEGER NOT NULL CHECK(review_version>=0),proof TEXT NOT NULL UNIQUE REFERENCES object_ref,
 FOREIGN KEY(action_id,run_id) REFERENCES route_action(id,run_id) DEFERRABLE INITIALLY DEFERRED) STRICT;
-- 生产测次按父链确定，不依赖时钟或结果返回的先后。重测受理时即淘汰前次。
CREATE INDEX ix_run_child ON run(passage_id,parent) WHERE purpose='Production';
CREATE VIEW current_attempt AS SELECT r.id,r.passage_id FROM run r
 WHERE r.mode='Live' AND r.purpose='Production'
 AND NOT EXISTS(SELECT 1 FROM run c WHERE c.passage_id=r.passage_id AND c.parent=r.id AND c.purpose='Production');
CREATE INDEX ix_item_version ON review_item(run_id,finding_id,event_id);
-- 记录每次实体请求。已核实未执行的 Held 行封存，设备是否真正到位由 P06 核实。
CREATE TABLE route_action(id TEXT PRIMARY KEY,passage_id TEXT NOT NULL REFERENCES passage,run_id TEXT NOT NULL REFERENCES result(run_id),device TEXT NOT NULL,epoch TEXT NOT NULL,seq INTEGER NOT NULL,destination TEXT NOT NULL CHECK(destination IN ('Pass','Reject','Buffer','Rework')),stage TEXT NOT NULL CHECK(stage IN ('Held','Requested','Confirmed','Unknown')),proof TEXT UNIQUE REFERENCES object_ref,UNIQUE(device,epoch,seq),UNIQUE(id,run_id),
 CHECK((stage IN ('Requested','Unknown') AND proof IS NULL) OR (stage IN ('Held','Confirmed') AND proof IS NOT NULL))) STRICT;
CREATE UNIQUE INDEX active_route ON route_action(passage_id) WHERE stage IN ('Requested','Unknown');
-- 逐项投影由同一批载荷产生。只看截至当前版、对该项最近一次有效写入。
CREATE VIEW eligible_pass AS SELECT p.action_id,p.run_id FROM pass_permit p
 JOIN current_attempt u ON u.id=p.run_id
 JOIN result r ON r.run_id=p.run_id LEFT JOIN review_head h ON h.run_id=p.run_id
 WHERE r.state='Completed' AND r.verdict<>'NotObservable'
 AND NOT EXISTS(SELECT 1 FROM route_action used WHERE used.id=p.action_id)
 AND NOT EXISTS(SELECT 1 FROM review_event later WHERE later.run_id=p.run_id AND later.version>h.version)
 AND ((r.verdict='OK' AND h.run_id IS NULL AND p.review_version=0) OR
      (h.status='Submitted' AND h.version=p.review_version AND EXISTS
        (SELECT 1 FROM review_event e JOIN review_item i ON i.event_id=e.id AND i.run_id=e.run_id
         WHERE e.run_id=p.run_id AND e.version=h.version AND e.decision='Accept')))
 AND NOT EXISTS (
   SELECT 1 FROM finding f WHERE f.run_id=p.run_id
   AND (f.required_review=1 OR EXISTS(SELECT 1 FROM review_item a WHERE a.run_id=f.run_id AND a.finding_id=f.id))
   AND coalesce((SELECT i.decision FROM review_item i JOIN review_event e ON e.id=i.event_id AND e.run_id=i.run_id
                 WHERE i.run_id=f.run_id AND i.finding_id=f.id AND e.version<=h.version
                 ORDER BY e.version DESC LIMIT 1),'Hold')<>'Accept');
CREATE TABLE inbox(source TEXT NOT NULL,command_id TEXT NOT NULL,body_hash TEXT NOT NULL,receipt TEXT NOT NULL,PRIMARY KEY(source,command_id)) STRICT;
CREATE TABLE fact(event_id TEXT PRIMARY KEY,station TEXT NOT NULL,epoch TEXT NOT NULL,seq INTEGER NOT NULL CHECK(seq>0),kind TEXT NOT NULL,aggregate_id TEXT NOT NULL,version INTEGER NOT NULL,envelope TEXT NOT NULL REFERENCES object_ref, UNIQUE(station,epoch,seq)) STRICT;
CREATE TABLE outbox(event_id TEXT NOT NULL REFERENCES fact,destination TEXT NOT NULL,state TEXT NOT NULL,attempts INTEGER NOT NULL DEFAULT 0,next_utc TEXT,receipt TEXT,PRIMARY KEY(event_id,destination)) STRICT;
CREATE INDEX ix_dispatch ON outbox(destination,state,next_utc);
CREATE TABLE audit(id TEXT PRIMARY KEY,subject TEXT NOT NULL,action TEXT NOT NULL,target TEXT NOT NULL,at_utc TEXT NOT NULL,correlation TEXT NOT NULL,detail TEXT NOT NULL REFERENCES object_ref) STRICT;
-- 新请求和重测串行。站内跨过站保留同一实物键。外部谱系及实物读回由 P06 核实。
CREATE TRIGGER retest_guard BEFORE INSERT ON run WHEN NEW.purpose='Production' AND
 (EXISTS(SELECT 1 FROM route_action WHERE passage_id=NEW.passage_id AND stage IN ('Requested','Unknown','Confirmed'))
  OR (NEW.parent IS NOT NULL AND NOT EXISTS(
      SELECT 1 FROM run r JOIN result end_state ON end_state.run_id=r.id
      JOIN passage p ON p.id=r.passage_id JOIN passage child ON child.id=NEW.passage_id
      WHERE r.id=NEW.parent AND r.purpose='Production' AND p.physical_id=child.physical_id))
  OR (EXISTS(SELECT 1 FROM current_attempt WHERE passage_id=NEW.passage_id)
      AND NOT EXISTS(SELECT 1 FROM current_attempt u JOIN result r ON r.run_id=u.id
                     WHERE u.passage_id=NEW.passage_id AND u.id=NEW.parent)))
 BEGIN SELECT RAISE(ABORT,'wrong predecessor or passage not held'); END;
CREATE TRIGGER route_scope BEFORE INSERT ON route_action WHEN NOT EXISTS(SELECT 1 FROM current_attempt WHERE id=NEW.run_id AND passage_id=NEW.passage_id)
 BEGIN SELECT RAISE(ABORT,'invalid physical scope'); END;
CREATE TRIGGER route_guard BEFORE INSERT ON route_action WHEN
 (NEW.destination='Pass' AND NOT EXISTS(SELECT 1 FROM eligible_pass WHERE run_id=NEW.run_id AND action_id=NEW.id))
 OR (NEW.destination<>'Pass' AND EXISTS(SELECT 1 FROM pass_permit WHERE action_id=NEW.id))
 OR NEW.stage<>'Requested'
 OR EXISTS(SELECT 1 FROM route_action WHERE passage_id=NEW.passage_id AND stage IN ('Requested','Unknown','Confirmed'))
 BEGIN SELECT RAISE(ABORT,'invalid route'); END;
CREATE TRIGGER route_edit BEFORE UPDATE ON route_action WHEN
 NEW.id<>OLD.id OR NEW.run_id<>OLD.run_id OR NEW.passage_id<>OLD.passage_id OR NEW.destination<>OLD.destination
 OR NEW.epoch<>OLD.epoch OR NEW.device<>OLD.device OR NEW.seq<>OLD.seq
 OR NOT ((OLD.stage='Requested' AND NEW.stage IN ('Confirmed','Unknown'))
      OR (OLD.stage='Unknown' AND NEW.stage IN ('Confirmed','Held')))
 BEGIN SELECT RAISE(ABORT,'invalid action transition'); END;
CREATE TRIGGER pass_permit_insert_guard AFTER INSERT ON pass_permit WHEN
 NOT EXISTS(SELECT 1 FROM eligible_pass WHERE action_id=NEW.action_id AND run_id=NEW.run_id)
 BEGIN SELECT RAISE(ABORT,'permit is not eligible for current review state'); END;
CREATE TRIGGER pass_permit_immutable BEFORE UPDATE ON pass_permit BEGIN SELECT RAISE(ABORT,'replace permit with a new action'); END;
CREATE TRIGGER pass_permit_no_delete BEFORE DELETE ON pass_permit BEGIN SELECT RAISE(ABORT,'permit history is append only'); END;
CREATE TRIGGER route_no_delete BEFORE DELETE ON route_action BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER run_no_change BEFORE UPDATE ON run BEGIN SELECT RAISE(ABORT,'immutable snapshot'); END;
CREATE TRIGGER run_no_remove BEFORE DELETE ON run BEGIN SELECT RAISE(ABORT,'immutable snapshot'); END;
CREATE TRIGGER finding_no_change BEFORE UPDATE ON finding BEGIN SELECT RAISE(ABORT,'immutable finding'); END;
CREATE TRIGGER finding_no_remove BEFORE DELETE ON finding BEGIN SELECT RAISE(ABORT,'immutable finding'); END;
CREATE TRIGGER item_no_change BEFORE UPDATE ON review_item BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER item_no_remove BEFORE DELETE ON review_item BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER review_scope BEFORE INSERT ON review_head WHEN NOT EXISTS(SELECT 1 FROM result WHERE run_id=NEW.run_id AND state='Completed') BEGIN SELECT RAISE(ABORT,'no completed run'); END;
CREATE TRIGGER finding_scope BEFORE INSERT ON finding WHEN NOT EXISTS(SELECT 1 FROM result WHERE run_id=NEW.run_id AND state='Completed') BEGIN SELECT RAISE(ABORT,'no completed run'); END;
CREATE TRIGGER result_no_change BEFORE UPDATE ON result BEGIN SELECT RAISE(ABORT,'immutable result'); END;
CREATE TRIGGER result_no_remove BEFORE DELETE ON result BEGIN SELECT RAISE(ABORT,'immutable result'); END;
CREATE TRIGGER review_no_change BEFORE UPDATE ON review_event BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER review_no_remove BEFORE DELETE ON review_event BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER audit_no_change BEFORE UPDATE ON audit BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER audit_no_remove BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT,'append only'); END;
-- Run 与 scope 和绑定在接板事务内一次写入。位 1=Top，位 2=Bottom。
CREATE TABLE run_scope(
 run_id TEXT PRIMARY KEY REFERENCES run, station_revision TEXT NOT NULL REFERENCES revision,
 installed INTEGER NOT NULL CHECK(installed IN (1,3)), enabled INTEGER NOT NULL CHECK(enabled IN (1,2,3)),
 required INTEGER NOT NULL CHECK(required IN (1,2,3)), activation_epoch INTEGER NOT NULL CHECK(activation_epoch>0),
 CHECK((installed & enabled)=enabled AND (enabled & required)=required)) STRICT;
CREATE TABLE head_binding(
 run_id TEXT NOT NULL REFERENCES run_scope, side INTEGER NOT NULL CHECK(side IN (1,2)),
 head TEXT NOT NULL CHECK(length(trim(head))>0), axis_group TEXT NOT NULL, calibration TEXT NOT NULL REFERENCES revision,
 plan TEXT NOT NULL REFERENCES object_ref, session_epoch INTEGER NOT NULL CHECK(session_epoch>0),
 PRIMARY KEY(run_id,side), UNIQUE(run_id,head), UNIQUE(run_id,axis_group), UNIQUE(run_id,side,head,plan,session_epoch)) STRICT;
CREATE TABLE head_receipt(
 run_id TEXT NOT NULL,side INTEGER NOT NULL,head TEXT NOT NULL,plan TEXT NOT NULL,session_epoch INTEGER NOT NULL,
 state TEXT NOT NULL CHECK(state IN ('Completed','Incomplete','Failed')), evidence TEXT NOT NULL REFERENCES object_ref,
 PRIMARY KEY(run_id,side),FOREIGN KEY(run_id,side,head,plan,session_epoch) REFERENCES head_binding(run_id,side,head,plan,session_epoch)) STRICT;
CREATE TABLE unit_exclusion(
 run_id TEXT NOT NULL, passage_id TEXT NOT NULL, unit_key TEXT NOT NULL, side INTEGER NOT NULL,policy TEXT NOT NULL REFERENCES revision,
 evidence TEXT NOT NULL REFERENCES object_ref, PRIMARY KEY(run_id,unit_key,side),
 FOREIGN KEY(run_id,side) REFERENCES head_binding, FOREIGN KEY(passage_id,unit_key) REFERENCES panel_unit) STRICT;
CREATE TRIGGER unit_scope BEFORE INSERT ON unit_exclusion WHEN NOT EXISTS(
 SELECT 1 FROM run WHERE id=NEW.run_id AND passage_id=NEW.passage_id)
 BEGIN SELECT RAISE(ABORT,'wrong passage'); END;
CREATE TRIGGER head_scope BEFORE INSERT ON head_binding WHEN NOT EXISTS(
 SELECT 1 FROM run_scope WHERE run_id=NEW.run_id AND (required & NEW.side)=NEW.side)
 BEGIN SELECT RAISE(ABORT,'unexpected head'); END;
CREATE TRIGGER result_heads BEFORE INSERT ON result WHEN NEW.state='Completed' AND NOT EXISTS(
 SELECT 1 FROM run_scope s WHERE s.run_id=NEW.run_id AND s.required=(
 SELECT sum(side) FROM head_receipt WHERE run_id=NEW.run_id AND state='Completed'))
 BEGIN SELECT RAISE(ABORT,'missing required side'); END;
CREATE TRIGGER run_scope_UPDATE BEFORE UPDATE ON run_scope BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER run_scope_DELETE BEFORE DELETE ON run_scope BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER run_scope_INSERT BEFORE INSERT ON run_scope WHEN EXISTS(SELECT 1 FROM result WHERE run_id=NEW.run_id) BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER head_binding_UPDATE BEFORE UPDATE ON head_binding BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER head_binding_DELETE BEFORE DELETE ON head_binding BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER head_binding_INSERT BEFORE INSERT ON head_binding WHEN EXISTS(SELECT 1 FROM result WHERE run_id=NEW.run_id) BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER head_receipt_UPDATE BEFORE UPDATE ON head_receipt BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER head_receipt_DELETE BEFORE DELETE ON head_receipt BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER head_receipt_INSERT BEFORE INSERT ON head_receipt WHEN EXISTS(SELECT 1 FROM result WHERE run_id=NEW.run_id) BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER unit_exclusion_UPDATE BEFORE UPDATE ON unit_exclusion BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER unit_exclusion_DELETE BEFORE DELETE ON unit_exclusion BEGIN SELECT RAISE(ABORT,'sealed run'); END;
CREATE TRIGGER unit_exclusion_INSERT BEFORE INSERT ON unit_exclusion WHEN EXISTS(SELECT 1 FROM result WHERE run_id=NEW.run_id) BEGIN SELECT RAISE(ABORT,'sealed run'); END;
COMMIT;
