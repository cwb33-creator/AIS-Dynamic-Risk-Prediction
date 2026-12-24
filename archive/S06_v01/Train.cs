using System;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using System.Globalization;
class Train{
class Row{
 public int id,f,y,tr; public int[] inner; public double[] x;
 public Row(string line){
 var a=line.Split(' ').Select(s=>double.Parse(s,CultureInfo.InvariantCulture)).ToArray();
 id=(int)a[0];f=(int)a[1];y=(int)a[2];tr=(int)a[3];inner=a.Skip(9).Select(q=>(int)q).ToArray();
 x=new double[]{1,(a[4]-80)/20,(a[5]-20)/5,(a[6]-97)/3,(a[7]-20)/15,a[8]};}
}
static Row[] R=File.ReadAllLines("private/M.txt").Select(s=>new Row(s)).ToArray();
static double dot(double[] b,double[] x){return b[0]*x[0]+b[1]*x[1]+b[2]*x[2]+b[3]*x[3]+b[4]*x[4]+b[5]*x[5];}
static double[] lam=Enumerable.Range(0,25).Select(i=>Math.Pow(10,1-.25*i)).ToArray();
class Fit{
 public Row[] a;public int[] wt; public double[] pen=new double[6],b=new double[6];int n;
 public Fit(Row[] ar,int[] w,int dim){
 a=ar;wt=w;n=dim;double[] m=new double[6];double N=0,Y=0;
 foreach(var r in a){double u=w[r.id];N+=u;Y+=u*r.y;for(int j=1;j<n;j++){m[j]+=u*r.x[j];pen[j]+=u*r.x[j]*r.x[j];}}
 if(Y==0||Y==N)throw new Exception("class");
 b[0]=Math.Log(Y/(N-Y));for(int j=1;j<n;j++){pen[j]-=m[j]*m[j]/N;if(pen[j]<=0)throw new Exception("zero");}}
 public void go(double l){
 var H=new double[36];var g=new double[6];
 for(int it=0;it<45;it++){
 Array.Clear(H,0,36);Array.Clear(g,0,6);
 foreach(var r in a){var x=r.x;double p=1/(1+Math.Exp(-(b[0]*x[0]+b[1]*x[1]+b[2]*x[2]+b[3]*x[3]+b[4]*x[4]+b[5]*x[5]))),w=wt[r.id],d=w*(r.y-p),v=w*p*(1-p);
 g[0]+=d*x[0];double t0=v*x[0];H[0]+=t0*x[0];
g[1]+=d*x[1];double t1=v*x[1];H[6]+=t1*x[0];H[7]+=t1*x[1];
g[2]+=d*x[2];double t2=v*x[2];H[12]+=t2*x[0];H[13]+=t2*x[1];H[14]+=t2*x[2];
g[3]+=d*x[3];double t3=v*x[3];H[18]+=t3*x[0];H[19]+=t3*x[1];H[20]+=t3*x[2];H[21]+=t3*x[3];
g[4]+=d*x[4];double t4=v*x[4];H[24]+=t4*x[0];H[25]+=t4*x[1];H[26]+=t4*x[2];H[27]+=t4*x[3];H[28]+=t4*x[4];
if(n==6){g[5]+=d*x[5];double t5=v*x[5];H[30]+=t5*x[0];H[31]+=t5*x[1];H[32]+=t5*x[2];H[33]+=t5*x[3];H[34]+=t5*x[4];H[35]+=t5*x[5];}
 }
 for(int j=0;j<n;j++){
 H[7*j]+=l*pen[j];g[j]-=l*pen[j]*b[j];
 for(int k=0;k<=j;k++){double h=H[6*j+k];for(int q=0;q<k;q++)h-=H[6*j+q]*H[6*k+q];
 if(j==k){if(!(h>0))throw new Exception("singular");H[7*j]=Math.Sqrt(h);}
 else{H[6*j+k]=h/H[7*k];g[j]-=H[6*j+k]*g[k];}}
 g[j]/=H[7*j];}
 double max=0;
 for(int j=n-1;j>=0;j--){for(int k=j+1;k<n;k++)g[j]-=H[6*k+j]*g[k];g[j]/=H[7*j];max=Math.Max(max,Math.Abs(g[j]));}
 for(int j=0;j<n;j++)b[j]+=g[j]/Math.Max(1,max);
 if(max<1e-7)return;
 }throw new Exception("iterations");}}
static double select(Row[] a,int[] w,int fold,int n){
 var loss=new double[25];for(int j=1;j<=5;j++){
 Func<Row,bool> val=r=>(fold==0?r.f:r.inner[fold-1])==j;
 var fit=new Fit(a.Where(r=>!val(r)).ToArray(),w,n);var test=a.Where(val).ToArray();
 for(int k=0;k<25;k++){fit.go(lam[k]);foreach(var r in test){double eta=dot(fit.b,r.x);loss[k]+=w[r.id]*Math.Log(1+Math.Exp((1-2*r.y)*eta));}}}
 return lam[Array.IndexOf(loss,loss.Min())];}
static void run(int seed){
 int[] w=new int[1113];Random rng=new Random(20261217+seed);
 for(int i=0;i<w.Length;i++)w[seed==0?i:rng.Next(w.Length)]++;
 var z=new double[R.Length*4];var res=new double[6*3*7];
 for(int f=seed==0?0:1;f<=5;f++){
 var tr=R.Where(r=>r.f!=f&&w[r.id]>0).ToArray();
 for(int k=0;k<3;k++){
 if(k==1)tr=tr.Where(r=>r.tr==1).ToArray();
 int n=k==2?6:5;double l=k==0?0:select(tr,w,f,n);
 var t=new Fit(tr,w,n);t.go(l);
 int off=7*(3*f+k);res[off]=l;Array.Copy(t.b,0,res,off+1,6);
 if(f==0)continue;
 for(int i=0;i<R.Length;i++){var r=R[i];if(r.f!=f)continue;z[4*i]=w[r.id];z[4*i+k+1]=dot(t.b,r.x);}
 }}
 var bytes=new byte[8*(z.Length+res.Length)];Buffer.BlockCopy(z,0,bytes,0,8*z.Length);Buffer.BlockCopy(res,0,bytes,8*z.Length,8*res.Length);
 File.WriteAllBytes("private/boot/"+seed+".bin",bytes);
}
static void Main(string[] args){Directory.CreateDirectory("private/boot");var start=DateTime.Now;
 Parallel.For(int.Parse(args[0]),int.Parse(args[1]),new ParallelOptions{MaxDegreeOfParallelism=9},s=>{try{run(s);}catch(Exception e){Console.WriteLine("failed "+s+" "+e.Message);}});
 Console.WriteLine("finished "+(DateTime.Now-start).TotalSeconds);}}
