"use strict";
const select = id => document.getElementById(id);
const form = select("setup");
const warn = select("notice");
const out = select("result");
function resetPreview() {
  out.hidden = true;
  select("preview").value = "";
  warn.textContent = select("mode").value === "scheduled" ?
    "발송자·수신자·이력 조회 계정을 한 주소로 설정합니다. 별도 승인과 예약 등록이 필요합니다." :
    "주소를 비워 두면 연결한 Gmail의 실제 프로필로 이력을 확인합니다.";
}
form.addEventListener("input", resetPreview);
form.addEventListener("submit", event => {
  event.preventDefault();
  resetPreview();
  try {
    const mode = select("mode").value;
    const files = makeKit(KIAT_DATA, mode, select("email").value);
    const url = URL.createObjectURL(new Blob(zipKit(files), {type:"application/zip"}));
    const a = document.createElement("a");
    a.download = "KIAT-private-"+mode+".zip"; a.href=url;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
    select("preview").value = files["02_기본지침.txt"];
    select("count").textContent = Object.keys(files).length+"개 파일을 준비했습니다. 압축을 풀고 00_시작.md부터 읽으세요.";
    out.hidden=false;
  } catch(e) { warn.textContent = e.message; }
});
select("choose").onclick = () => { select("preview").focus(); select("preview").select(); };
window.addEventListener("pageshow",resetPreview);
resetPreview();

const picker=select("originalFiles"),check=select("checkOriginal"),save=select("saveOriginal");
const statusBox=select("originalStatus"),includeHistory=select("history");
let verified=null,sequence=0;
function report(message,error=false){
  statusBox.textContent=message;
  statusBox.dataset.error=String(error);
}
function clearArchive(){
  sequence++;verified=null;includeHistory.checked=false;
  select("exportOriginal").hidden=true;check.disabled=false;
  report("네 파일을 선택한 뒤 검사를 시작하세요.");
}
picker.addEventListener("change",clearArchive);
select("clear").onclick=()=>{form.reset();picker.value="";clearArchive();resetPreview();};
function showCount(){
  if(!verified)return;
  const r=verified.report;
  save.textContent="설정과 원본 "+(r.files-(includeHistory.checked?0:r.history_files)).toLocaleString("ko-KR")+"개 저장";
}
includeHistory.onchange=showCount;
check.onclick=async()=>{
  clearArchive();
  const revision=sequence;
  check.disabled=true;
  try{
    const result=await BackupReader.verify(picker.files,message=>{if(sequence===revision)report(message);});
    if(sequence!==revision)return;
    verified=result;
    const r=verified.report;
    report("목록과 일치한 원본 "+r.files+"개 중 회차 기록은 "+r.history_files+"개입니다. 제외 목록 "+r.excluded+"개와 목록 밖 항목 "+r.unlisted_skipped+"개는 복원본에 넣지 않습니다.");
    includeHistory.disabled=!r.history_files;
    showCount();select("exportOriginal").hidden=false;
  }catch(e){if(sequence===revision)report(e.message,true);}
  finally{if(sequence===revision)check.disabled=false;}
};
save.onclick=()=>{
  if(!verified || !form.reportValidity())return;
  try{
    const mode=select("mode").value;
    const setup=makeKit(KIAT_DATA,mode,select("email").value);
    const files=BackupReader.combine(verified,setup,includeHistory.checked);
    const url=URL.createObjectURL(new Blob(zipKit(files),{type:"application/zip"}));
    const a=document.createElement("a");
    a.download="KIAT-private-restore-"+mode+".zip";a.href=url;
    document.body.appendChild(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
    report("복원 ZIP을 만들었습니다. 압축을 풀고 00_복원안내.md를 확인하세요.");
  }catch(e){report(e.message,true);}
};
