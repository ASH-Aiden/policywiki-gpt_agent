"use strict";
function testKit(make,zip,data) {
  let checks = 0;
  function check(ok, label) {
    if (!ok) throw Error("FAIL: "+label);
    checks++;
  }
  function crc(bytes) {
    let acc = 0xffffffff;
    for(const byte of bytes) {
      acc ^= byte;
      for(let bit=0;bit<8;bit++) acc = acc&1 ? (acc>>>1)^0xedb88320 : acc>>>1;
    }
    return (~acc)>>>0;
  }
  const mock = "agent+local@demo.test";
  const snapshot = JSON.stringify(data);
  for(const [mode,email] of [["review",""],["review",mock],["scheduled",mock.toUpperCase()]]) {
    const active = mode==="scheduled";
    const kit = make(data,mode,email);
    const cfg=JSON.parse(kit["private/settings.json"]);
    check(Object.keys(kit).length===11,"11 files");
    check(Object.keys(kit).filter(k=>k.startsWith("references/")).length===4,"4 references");
    check(cfg.schedule.enabled===active && cfg.delivery.send_email===active,"mode");
    check(cfg.delivery.create_email_draft===false && cfg.delivery.publish_website===false,"no draft or post");
    check(cfg.gmail.history_mailbox_email===(email?mock:null),"history account");
    check(cfg.gmail.sender_email===(active?mock:null) && cfg.gmail.recipient_email===cfg.gmail.sender_email,"self only");
    check(cfg.schedule.timezone==="Asia/Seoul" && cfg.schedule.local_time==="01:00" && cfg.schedule.weekdays.join()==="MO,TU,WE,TH,FR","schedule");
    check(kit["03_예약추가지침.txt"].startsWith((active ? data.docs.scheduled : data.docs.review).trim()),"schedule text");
    check(kit["02_기본지침.txt"].includes(kit["private/settings.json"]),"attached settings");
    check(data.profile.skills.length===13 && new Set(data.profile.skills).size===13,"skills");
    check(!JSON.stringify(kit).includes("undefined"),"fully populated");
    const parts=zip(kit);
    const raw=new Uint8Array(parts.reduce((len,a)=>len+a.length,0));
    let at=0;
    for (const a of parts) {raw.set(a,at);at+=a.length;}
    const v=new DataView(raw.buffer);
    const u16=p=>v.getUint16(p,true), u32=p=>v.getUint32(p,true);
    const end=raw.length-22;
    check(u32(end)===0x06054b50 && u16(end+10)===11,"ZIP footer");
    let pos=u32(end+16);
    check(pos+u32(end+12)===end,"directory size");
    for (const [path,value] of Object.entries(kit)) {
      const name = new TextEncoder().encode(path);
      const body = new TextEncoder().encode(value);
      const off=u32(pos+42);
      check(u32(pos)===0x02014b50 && u32(off)===0x04034b50 && u16(off+6)===2048,"headers");
      check(u16(pos+28)===name.length && name.every((b,i)=>raw[pos+46+i]===b && raw[off+30+i]===b),"UTF8 name");
      check(u32(pos+24)===body.length && u32(off+14)===crc(body) && u32(pos+16)===crc(body),"CRC & size");
      check(body.every((b,i)=>raw[off+30+name.length+i]===b),"content");
      pos+=46+name.length;
    }
    check(pos===end,"last entry");
  }
  for (const bad of ["","fake","a@b","a@example.invalid","a@example.com","a@b.test,c@d.test","a@b.test\nBcc: b@c.test"]) {
    let caught=false;
    try {make(data,"scheduled",bad);} catch(e) {caught=true;}
    check(caught,"rejected invalid mailbox");
  }
  check(snapshot===JSON.stringify(data),"immutable defaults");
  return checks;
}
if(typeof module!=="undefined" && require.main===module) {
  const fs=require("node:fs");
  const path=require("node:path");
  const {makeKit,zipKit}=require("./pack.js");
  const data=JSON.parse(fs.readFileSync(path.join(__dirname,"data.js"),"utf8").trim().slice("const KIAT_DATA = ".length,-1));
  console.log("Passed",testKit(makeKit,zipKit,data),"checks");
}
