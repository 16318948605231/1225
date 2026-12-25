// In-memory WPF layout probe. This assembly is never used by the product.
using System;
using System.IO;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Documents;
using System.Windows.Automation;
using System.Windows.Automation.Peers;
using System.Windows.Automation.Provider;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using DevExpress.Xpf.Core;
using DevExpress.Xpf.Bars;
using DevExpress.Xpf.Editors;
using System.Collections.Generic;
using System.Linq;

internal static class Probe {
    static SolidColorBrush B(string hex)=>new((Color)ColorConverter.ConvertFromString("#"+hex));
    static TextBlock Label(string text, int size=14, string ink="172B40", bool bold=false) =>
        new(){Text=text, FontSize=size, Foreground=B(ink), FontWeight=bold?FontWeights.SemiBold:FontWeights.Normal,
              VerticalAlignment=VerticalAlignment.Center, Margin=new Thickness(10,0,10,0)};
    static Grid GridOf(string rows,string cols,string color){
        var grid=new Grid{Background=B(color)};
        foreach(var n in rows.Split(' '))grid.RowDefinitions.Add(new(){Height=n=="*"?new GridLength(1,GridUnitType.Star):new GridLength(int.Parse(n))});
        foreach(var n in cols.Split(' '))grid.ColumnDefinitions.Add(new(){Width=n=="*"?new GridLength(1,GridUnitType.Star):new GridLength(int.Parse(n))});
        return grid;
    }
    static T Add<T>(Grid parent,T el,int row=0,int col=0) where T:FrameworkElement{
        Grid.SetRow(el,row);Grid.SetColumn(el,col);parent.Children.Add(el);return el;
    }
    static void Ensure(bool ok,string why){if(!ok)throw new InvalidOperationException(why);}
    static SimpleButton Button(string id,string caption){
        var b=new SimpleButton{Content=caption,FontSize=14,Height=40,Margin=new Thickness(4,0,4,0)};
        AutomationProperties.SetAutomationId(b,id);AutomationProperties.SetName(b,caption);return b;
    }
    static DrawingImage Frame(double half){
        var dv=new DrawingGroup();
        using(var p=dv.Open()){
            void box(int x,int y,int w,int h,string c,int rad=3)=>p.DrawRoundedRectangle(B(c),null,new Rect(x,y,w,h),rad,rad);
            void line(double x,double y,double a,double b,string c,int n=2)=>p.DrawLine(new Pen(B(c),n),new Point(x,y),new Point(a,b));
            void mark(string str,int x,int y,string c,int sz)=>p.DrawText(new FormattedText(str,
                System.Globalization.CultureInfo.InvariantCulture,FlowDirection.LeftToRight,new Typeface("Consolas"),sz,B(c),1),new Point(x,y));
            box(0,0,800,340,"123F3D");
            for(int i=0;i<6;i++){
                int y=15+i*11;
                line(0,y,175-i*11,y,"205754",5);line(175-i*11,y,240-i*11,65+y,"205754",5);
                line(800,340-y,625+i*11,340-y,"205754",5);line(625+i*11,340-y,560+i*11,275-y,"205754",5);
            }
            for(int i=0;i<5;i++)foreach(var side in new[]{0,1}){
                int x=side==0?55:667; int y=65+i*47;
                box(x,y,82,29,"B3AD8C");box(x+15,y-1,52,31,"313739");mark("102",x+25,y+3,"E6ECE4",17);
                p.DrawEllipse(B("B9A871"),new Pen(B("193E38"),2),new Point(x+(side==0?107:-23),y+16),8,8);
            }
            box(207,100,386,140,"DFE8D7");box(212,105,376,130,"123F3D");
            box(202,123,396,94,"B5B5AE");box(213,127,374,86,"DFDDCA");
            box(249,109,302,122,"191E27",12);box(255,114,290,112,"30353C",10);
            box(279,115,26,110,"E7EBDF");mark("SS14",355,140,"D3D9D2",43);mark("CR7",212,49,"E7EBDF",34);
            mark("K",214,246,"DFE8D7",28);mark("A",561,246,"DFE8D7",28);
            foreach(int cx in new[]{292,508}){
                double w=half*2;var col=cx==292?"47D7FA":"FFCA60";
                p.DrawRectangle(null,new Pen(B(col),2),new Rect(cx-w/2,88,w,164));
                if(cx==292){
                    foreach(double x in new[]{cx-half,cx+half})foreach(int y in new[]{88,170,252})
                        p.DrawRectangle(B(col),null,new Rect(x-4,y-4,8,8));
                    line(cx,88,cx,63,col);p.DrawEllipse(B("101D2A"),new Pen(B(col),2),new Point(cx,57),6,6);
                }
            }
            line(665,314,765,314,"E7EBDF",3);mark("100 px",680,286,"E7EBDF",16);
        }
        dv.Freeze();return new DrawingImage(dv);
    }

    static void Trial(int width,int height,double scale,string lang,string path){
        bool en=lang=="en";
        var root=GridOf("48 48 8 * 8 64 32","*","EDF1F5");
        root.SetValue(TextElement.FontFamilyProperty,new FontFamily(en?"Segoe UI":lang=="tw"?"Microsoft JhengHei UI":"Microsoft YaHei UI"));
        string S(string cn,string tw,string english)=>en?english:lang=="tw"?tw:cn;
        var header=Add(root,GridOf("*","* 356","172B40"));
        Add(header,Label(S("检测编程     /     单项调整       ·       离线仿真","檢測編程     /     單項調整       ·       離線模擬","Inspection editor    /    Offline simulation"),19,"FFFFFF",true));
        Add(header,Label(S("编程员    ·    合成图    /    无设备连接","編程員    ·    合成圖    /    未連接設備","Programmer    ·    Synthetic frame    /    No device"),14,"BFD5EB"),0,1);
        var commands=Add(root,GridOf("*","* 186 184","FFFFFF"),1);
        Add(commands,Label(S("子板 01      /      上侧      /      CR7   肖特基二极管      /      极性","子板 01      /      上側      /      CR7   蕭特基二極體      /      極性","Unit 01    /    Top    /    CR7    Schottky diode    /    Polarity"),16,"172B40",true));
        var change=Add(commands,Button("Increase",S("＋   增大搜索范围","＋   增大搜尋範圍","＋   Widen search")),0,1);
        var reset=Add(commands,Button("Reset",S("↶   还原本例","↶   還原本例","↶   Reset example")),0,2);
        var band=Add(root,GridOf("*",width>=1720?"238 8 * 8 367":"48 8 * 8 344","EDF1F5"),3);
        band.Margin=new Thickness(12,0,12,0);
        var parts=Add(band,GridOf("46 42 42 42 *","*","FFFFFF"));
        var titles=width>=1720?new[]{S("本板元件","本板元件","Parts"),"R32     0603","CR7     SS14","C20     0402"}:new[]{"01","R32","CR7","C20"};
        for(int i=0;i<4;i++){
            var tile=Add(parts,GridOf("*","*",i==2?"DCEBFF":"FFFFFF"),i);
            var l=Add(tile,Label(titles[i],14,i==2?"1760B7":"52667B",i==2));
            l.Margin=new Thickness(0);l.HorizontalAlignment=HorizontalAlignment.Center;
        }
        var canvas=Add(band,GridOf("40 * 36","*","101D2A"),0,2);
        Add(canvas,Label(S("原图    /    上侧   ·   FOV 03    /    仿真帧 01    ·    800 × 340 px","原圖    /    上側   ·   FOV 03    /    模擬影格 01    ·    800 × 340 px","Source    /    Top   ·   FOV 03    /    Simulated frame 01    ·    800 × 340 px"),14,"D7E7F6"));
        var pic=Add(canvas,new Image{Source=Frame(36),Stretch=Stretch.Uniform,Margin=new Thickness(10,0,10,0)},1);
        Add(canvas,Label(S("青框   阴极标志搜索区          黄框   对端核对区          图像坐标   px","青框   陰極標誌搜尋區          黃框   對端核對區          影像座標   px","Cyan   Cathode search          Yellow   Opposite end          Image coordinates   px"),14,"B9DFED"),2);
        var side=Add(band,GridOf("46 38 38 40 48 44 38 *","*","FFFFFF"),0,4);
        Add(side,Label(S("极性检查    /    D04","極性檢查    /    D04","Polarity check    /    D04"),17,"172B40",true));
        Add(side,Label(S("料号      SS14      ·      封装   SMA","料號      SS14      ·      封装   SMA","Part      SS14      ·      Package   SMA")),1);
        Add(side,Label(S("批准方向    阴极在左    ·    只读","批准方向    陰極在左    ·    只讀","Approved    Cathode on left    ·    Read only")),2);
        Add(side,Label(S("标志搜索半宽   (px)","標誌搜尋半寬   (px)","Search half-width   (px)"),15,"172B40",true),3);
        var edit=Add(side,new SpinEdit{Value=36,MinValue=1,MaxValue=80,IsFloatValue=false,Height=40,FontSize=18,Margin=new Thickness(10,0,10,0)},4);
        AutomationProperties.SetAutomationId(edit,"SearchRange");
        Add(side,Label(S("本例 1–80 px   ·   不改变批准方向","本例 1–80 px   ·   不改變批准方向","Example 1–80 px   ·   Direction is locked"),14,"52667B"),5);
        Add(side,Label(S("前值    36 px      /      原始帧不变","前值    36 px      /      原始影格不變","Previous    36 px    /    Same source frame")),6);
        var note=Add(side,Label(S("本例只验证布局和回执顺序。\\n不计算真实极性，不保存程序。","本例只驗證配置和回執順序。\\n不計算實際極性，不儲存程式。","Layout and response order only.\\nNo inspection or recipe changes.").Replace("\\n","\n"),14,"52667B"),7);
        var feedback=Add(root,GridOf("*","7 *","E4F3F0"),5);
        Add(feedback,GridOf("*","*","00735F"));
        var status=Add(feedback,Label("",16,"00624F",true),0,1);
        var bar=Add(root,new StatusBarControl(),6);
        bar.Items.Add(new BarStaticItem{Content=S("离线仿真    /    编程员         ·         仅验证界面         ·         无生产写入","離線模擬    /    編程員         ·         僅驗證界面         ·         無生產寫入","Offline simulation    /    Programmer    ·    Layout probe    ·    No production writes")});
        int revision=0; int dropped=0;
        void Receive(int gen,int value){
            if(gen!=revision){dropped++;return;}
            status.Text=S($"临时反馈    ·    第 {gen} 次      搜索半宽 {value} px       |       示例回执已到，尚未保存",
                $"暫時結果    ·    第 {gen} 次      搜尋半寬 {value} px       |       範例回執已到，尚未儲存",
                $"Preview    ·    Edit {gen}      Half-width {value} px       |       Sample response received, unsaved");
        }
        void Changed(){
            int value=(int)edit.Value;
            int prev=revision++;
            pic.Source=Frame(value);
            Receive(revision,value);Receive(prev,0);
        }
        edit.EditValueChanged+=(_,_)=>Changed();
        change.Click+=(_,_)=>edit.Value=Math.Min(80,edit.Value+4);
        reset.Click+=(_,_)=>edit.Value=36;
        var size=new Size(width,height);
        void Arrange(){
            root.Measure(size);root.Arrange(new Rect(size));root.UpdateLayout();
            Dispatcher.CurrentDispatcher.Invoke(()=>{},DispatcherPriority.ApplicationIdle);
            root.UpdateLayout();
        }
        Arrange();revision=0;dropped=0;Changed();
        void Invoke(SimpleButton b){
            var peer=UIElementAutomationPeer.CreatePeerForElement(b);
            var inv=peer?.GetPattern(PatternInterface.Invoke) as IInvokeProvider;
            Ensure(inv!=null,"No Invoke provider");
            inv.Invoke();Arrange();
        }
        Invoke(change);Invoke(change);
        Ensure(edit.Value==44 && revision==3 && dropped==3 && status.Text.Contains("44 px"),"response ordering "+status.Text);
        foreach(var ctrl in new FrameworkElement[]{canvas,pic,edit,feedback,change,reset,status,note,bar}){
            var box=ctrl.TransformToAncestor(root).TransformBounds(new Rect(ctrl.RenderSize));
            Ensure(box.Width>0 && box.Height>0 && new Rect(size).Contains(box),"control out of bounds: "+ctrl.GetType()+" "+box);
        }
        foreach(var group in new[]{header,commands,canvas,side,feedback,parts}){
            foreach(var txt in group.Children.OfType<TextBlock>()){
                var backup = txt.RenderSize;
                txt.Measure(new Size(double.PositiveInfinity,double.PositiveInfinity));
                Ensure(txt.DesiredSize.Width-txt.Margin.Left-txt.Margin.Right<=backup.Width+1 &&
                       txt.DesiredSize.Height-txt.Margin.Top-txt.Margin.Bottom<=backup.Height+1, "text too long: "+txt.Text);
            }
        }
        Arrange();
        Ensure(canvas.ActualWidth>=728 && canvas.ActualHeight>=392,"viewport");
        int w=(int)(width*scale),h=(int)(height*scale);
        var bmp=new RenderTargetBitmap(w,h,96*scale,96*scale,PixelFormats.Pbgra32);
        bmp.Render(root);
        var png=new PngBitmapEncoder();
        png.Frames.Add(BitmapFrame.Create(bmp));
        string file=$"preview-{width}-{lang}.png";
        using(var stream=File.Create(Path.Combine(path,file)))png.Save(stream);
        Invoke(reset);Ensure(edit.Value==36 && status.Text.Contains("36 px"),"reset");
        Console.WriteLine($"{file} {width}x{height} DIP {w}x{h} px viewport={canvas.ActualWidth}x{canvas.ActualHeight} UIA peer +4 +4 reset, stale dropped={dropped}");
    }

    [STAThread]
    public static void Main(string[] args){
        var app=new Application();
        var dir=args[0];Directory.CreateDirectory(dir);
        Console.WriteLine(typeof(SimpleButton).Assembly.FullName);
        foreach(var m in new[]{(1920,1000,1.0),(1536,784,1.25),(1280,640,1.5),(1160,600,1.5)})
            foreach(var lang in new[]{"cn","tw","en"}) Trial(m.Item1,m.Item2,m.Item3,lang,dir);
        app.Shutdown();
    }
}
