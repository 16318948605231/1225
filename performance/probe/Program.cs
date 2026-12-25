using System.Diagnostics;
using System.Globalization;
CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
const int N = 4000*3000, count=300;
var a=new byte[N]; var b=new byte[N]; var c=new byte[N];
var rgb=new byte[3*N]; var copy=new byte[rgb.Length];
var dst=new byte[N]; var other=new byte[N]; var crops=new byte[64*128*128];
var rng=new Random(12345);
foreach(var src in new[]{a,b,c,rgb}) rng.NextBytes(src);
void Crop() {
    for(int k=0;k<64;k++) for(int y=0;y<128;y++)
        a.AsSpan((k/8*365+y)*4000+k%8*495,128).CopyTo(crops.AsSpan((128*k+y)*128,128));
}
void Blend() {
    for(int i=0;i<N;i++) dst[i]=(byte)((a[i]+2*b[i]+c[i]+2)>>2);
}
var ops = new (string id, Action op)[] {
    ("copy12", ()=>a.CopyTo(dst,0)), ("copy36",()=>rgb.CopyTo(copy,0)), ("crop64", Crop),
    ("blend12",Blend), ("pair12",()=>Parallel.Invoke(()=>a.CopyTo(dst,0),()=>b.CopyTo(other,0)))
};
Console.WriteLine($"{DateTimeOffset.Now:O} .NET {Environment.Version} threads={Environment.ProcessorCount} ticks/s={Stopwatch.Frequency}");
using var output = new StreamWriter("samples.csv");
output.WriteLine("operation,sample,elapsed_ms");
foreach(var (id,op) in ops) {
    for(int i=0;i<40;i++) op();
    var elapsed=new double[count];
    for(int i=0;i<count;i++) {
        long start=Stopwatch.GetTimestamp();
        op();
        elapsed[i]=Stopwatch.GetElapsedTime(start).TotalMilliseconds;
    }
    if(id=="copy12" || id=="pair12") Check(dst.AsSpan().SequenceEqual(a));
    if(id=="pair12") Check(other.AsSpan().SequenceEqual(b));
    if(id=="copy36") Check(copy.AsSpan().SequenceEqual(rgb));
    if(id=="crop64") for(int i=0;i<crops.Length;i++)
        Check(crops[i]==a[(i/(128*128*8)*365+i/128%128)*4000+i/16384%8*495+i%128]);
    if(id=="blend12") for(int i=0;i<N;i++) Check(dst[i]==(a[i]+2*b[i]+c[i]+2)/4);
    for(int i=0;i<count;i++) output.WriteLine($"{id},{i+1},{elapsed[i]:F6}");
    Array.Sort(elapsed);
    Console.WriteLine($"{id} n={count} P50={elapsed[149]:F4} P95={elapsed[284]:F4} P99={elapsed[296]:F4} Max={elapsed[^1]:F4} ms verified");
}
static void Check(bool ok) { if(!ok) throw new Exception("output mismatch"); }
