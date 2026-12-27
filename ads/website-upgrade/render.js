// node render.js <fps> <lebar> <output.mp4>  |  node render.js still 1.2,5.5 out-prefix
const {chromium}=require('playwright'),{spawnSync}=require('child_process'),fs=require('fs'),path=require('path'),os=require('os');
const DUR=22,here=__dirname;
(async()=>{const a=process.argv.slice(2),b=await chromium.launch({args:['--allow-file-access-from-files']});
const mk=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+here+'/scene.html');await p.evaluate(()=>ready);return p};
if(a[0]=='still'){const p=await mk();for(const t of a[1].split(',')){await p.evaluate(t=>draw(+t),t);await p.screenshot({path:`${a[2]}${t}.png`})}await b.close();return}
const fps=+a[0],w=+a[1],out=path.resolve(a[2]),d=fs.mkdtempSync(path.join(process.env.TMPDIR||os.tmpdir(),'fr-')),n=DUR*fps;let i=0;
await Promise.all([...Array(4)].map(async()=>{const p=await mk();while(i<n){const k=i++;await p.evaluate(t=>draw(t),k/fps);await p.screenshot({path:`${d}/${String(k).padStart(5,'0')}.jpg`,type:'jpeg',quality:96})}}));await b.close();
fs.mkdirSync(path.dirname(out),{recursive:true});
const r=spawnSync('ffmpeg',['-y','-v','error','-framerate',fps,'-i',`${d}/%05d.jpg`,'-i',here+'/build/audio.wav','-vf',`scale=${w}:-2:out_color_matrix=bt709:out_range=tv,format=yuv420p`,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','20','-preset','slow','-af','loudnorm=I=-16:TP=-1.5:LRA=11,volume=-1.2dB','-c:a','aac','-b:a','192k','-ar','48000','-t',DUR,'-movflags','+faststart',out],{stdio:'inherit'});
fs.rmSync(d,{recursive:true});process.exit(r.status)})();
