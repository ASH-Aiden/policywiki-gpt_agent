"use strict";
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const crypto=require("node:crypto");
if(!globalThis.crypto)globalThis.crypto=crypto.webcrypto;
const {File}=require("node:buffer");
const {makeKit,zipKit}=require("./pack.js");
const {BackupReader}=require("./private-backup.js");
const read=n=>fs.readFileSync(path.join(process.argv[2],n));
const file=(n,bytes=read(n))=>new File([bytes],n);
const data=JSON.parse(fs.readFileSync(path.join(__dirname,"data.js"),"utf8").trim().slice("const KIAT_DATA = ".length,-1));
const hash=bytes=>crypto.createHash("sha256").update(bytes).digest("hex");
async function test() {
  const html=fs.readFileSync(path.join(__dirname,"../restore.html"),"utf8");
  const ui=fs.readFileSync(path.join(__dirname,"ui.js"),"utf8");
  const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(new Set(ids).size,ids.length);
  for(const match of ui.matchAll(/select\("([^"]+)"\)/g))assert.ok(ids.includes(match[1]),match[1]);
  assert.deepEqual([...html.matchAll(/script src="([^"]+)"/g)].map(m=>m[1]),["restore/data.js","restore/pack.js","restore/private-backup.js","restore/ui.js"]);
  assert.ok(html.includes("connect-src 'none'"));
  const inputs=["backup.zip","inventory.csv","omissions.csv","sums.txt"].map(n=>file(n));
  const full=await BackupReader.verify(inputs.slice().reverse());
  assert.equal(full.report.sidecars_checked,true);
  assert.equal(full.report.unlisted_skipped,1);
  const setup=makeKit(data,"review","");
  for(const all of [true,false]){
    const out=BackupReader.combine(full,setup,all);
    assert.ok(out["setup/02_기본지침.txt"].includes("original/"));
    assert.ok(out["setup/04_검토시험.md"].includes("원본 연결 확인"));
    assert.notEqual(out["setup/02_기본지침.txt"],setup["02_기본지침.txt"]);
    fs.writeFileSync(path.join(process.argv[2],all?"full.zip":"core.zip"),Buffer.concat(zipKit(out)));
  }
  function replace(n,b,rehash=true){
    const list=inputs.slice();
    list[n]=file(inputs[n].name,b);
    if(rehash)list[3]=file("sums.txt",read("sums.txt").toString().replace(hash(read(inputs[n].name)),hash(b)));
    return list;
  }
  const bad=read("backup.zip");
  bad[bad.indexOf(Buffer.from("fixture"))]^=1;
  await assert.rejects(BackupReader.verify(replace(0,bad,false)),/SHA-256/);
  await assert.rejects(BackupReader.verify(replace(0,bad)),/CRC/);
  await assert.rejects(BackupReader.verify(inputs.slice(0,2)),/선택/);
  await assert.rejects(BackupReader.verify(replace(3,"invalid",false)),/SHA256SUMS/);
  const badpath=Buffer.from(read("backup.zip").toString("latin1").replaceAll("test-root/","../t-root/"),"latin1");
  await assert.rejects(BackupReader.verify(replace(0,badpath)),/경로/);
  const wrong=Buffer.from(read("inventory.csv").toString().replace(/[0-9a-f]{64}/,"0".repeat(64)));
  await assert.rejects(BackupReader.verify(replace(1,wrong)),/파일 목록/);
  const omission=Buffer.from(read("omissions.csv").toString().replace("skip","wrong"));
  await assert.rejects(BackupReader.verify(replace(2,omission)),/제외 목록/);
  console.log("Synthetic archive validated. Seven invalid inputs rejected.");
}
test().catch(error=>{console.error(error);process.exitCode=1;});
