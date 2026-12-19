const fs=require("fs"),path=require("path"),validator=require(process.argv[2]);
const dir=path.resolve(__dirname,'../Exports')+'/';
(async()=>{
let rows={};
for (let f of fs.readdirSync(dir).filter(v=>v.endsWith('.glb'))) {
 let b=fs.readFileSync(dir+f),rep=await validator.validateBytes(new Uint8Array(b),{uri:f,maxIssues:0}),issues=rep.issues;
 let doc=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
 if(issues.numErrors+issues.numWarnings)console.log(f,issues.numErrors,issues.numWarnings,issues.messages.slice(0,1));
 rows[f]={errors:issues.numErrors,warnings:issues.numWarnings,infos:issues.numInfos,triangles:rep.info?.totalTriangleCount,nodes:doc.nodes.length,images:(doc.images||[]).length,materials:doc.materials.length,external:(doc.images||[]).some(i=>i.uri!==undefined),messages:issues.messages.filter(a=>a.severity<2).slice(0,3),truncated:issues.truncated}
}
fs.writeFileSync(path.resolve(__dirname,'../Documentation/glTF.json'),JSON.stringify(rows,null,2))
})()



