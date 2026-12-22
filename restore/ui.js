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
select("clear").onclick = () => { form.reset(); resetPreview(); };
window.addEventListener("pageshow",resetPreview);
resetPreview();
