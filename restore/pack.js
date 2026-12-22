"use strict";
// No storage, remote calls, or mail integration. Everything stays in memory.
function makeKit(data, mode, rawAccount) {
  if (!["review", "scheduled"].includes(mode)) throw Error("실행 유형을 확인하세요.");
  const active = mode === "scheduled";
  const email = rawAccount.trim().toLowerCase();
  if ((active || email) && (!/^[a-z0-9._%+-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+$/.test(email)
      || /(?:\.invalid|@example\.(?:com|org|net))$/.test(email) || email.includes("..")
      || email.length > 254 || email.startsWith(".") || email.includes(".@"))) {
    throw Error("실제 연결할 Gmail 계정 한 곳을 입력하세요. 검토용은 비워 두어도 됩니다.");
  }
  const profile = data.profile, doc = data.docs;
  const settings = JSON.parse(doc.settings);
  settings.mode = mode;
  settings.gmail.history_mailbox_email = email || null;
  settings.gmail.sender_email = settings.gmail.recipient_email = active ? email : null;
  settings.delivery.send_email = active;
  settings.delivery.authorization_scope = active ? "본인 1인, 월~금 01:00 KST 조사 후 검수 통과한 정기 회차마다 1회. 설치자의 별도 승인과 실제 예약 필요" : null;
  settings.schedule = {...profile.schedule, enabled:active};
  const config = JSON.stringify(settings,null,2) + "\n";
  const headline = active ? "정기 발행용 설정안" : "검토용 설정";
  const guard = active ?
    "실제 정기 회차에서 설치자의 명시적인 별도 승인과 설정이 일치할 때만 발송한다. 이 문서의 설정안 자체는 발송 승인이 아니다. 시험·검토·미리보기에서는 발송·초안·게시를 하지 않는다." :
    "이번 설치는 review 전용이다. 모든 요청과 시험에서 이메일 발송·초안·게시·예약 등록을 하지 않는다.";
  const settingsText = "\n\n## " + headline + "\n\n" + guard + "\n\n~~~json\n" + config + "~~~\n";
  const sections = [
    ["회차 실행",doc.workflow],["웹 발행처",doc.web],["지정 메일링",doc.mailings],
    ["수집 대장 기준","~~~json\n"+doc.catalog+"~~~"],["보낸편지함 중복 대조",doc.duplicates],
    ["선정목록 작성 양식",doc.register],["기록과 재개",doc.handoff],
    ["비공개 회차 상태 양식","~~~json\n"+doc.state+"~~~"]
  ];
  const ref = "# KIAT 운영 참조\n\n참조자료의 예시와 빈 양식은 새 회차의 사실이나 증거로 쓰지 않는다.\n\n" +
    sections.map(([key,value])=>"# "+key+"\n\n"+value.trim()).join("\n\n---\n\n")+"\n";
  const files = {
    "00_시작.md": "# "+profile.name+" · "+headline+"\n\n"+guard+"\n\n"+
      "1. ChatGPT 관리자 화면에서 "+profile.marketplace.source+" 저장소를 가져온다. Path는 비운다. 설치된 "+profile.marketplace.plugin+"의 13개 스킬과 웹·Gmail·파일 실행 도구를 확인한다.\n"+
      "2. 새 비공개 에이전트에 01 파일의 이름과 설명을 적용한다. 02의 전문을 기본 지침에 넣고 references 폴더의 파일 4개만 각각 첨부한다. 압축파일 전체를 참고자료로 중복 첨부하지 않는다.\n"+
      "3. Gmail을 직접 연결한다. 04 파일의 진단과 검토 회차를 먼저 실시한다. 에이전트 이름과 검수할 상황별 기준을 확인한다.\n"+
      (active ? "4. 설치자가 별도로 승인한 경우에만 기존 예약을 먼저 확인하고 월~금 01:00 Asia/Seoul의 ChatGPT 예약에 03 전문을 추가한다. 같은 회차가 중복 실행되지 않게 한다.\n" :
       "4. 검토만 할 때는 예약을 만들지 않는다. 03은 검토용 반복 실행을 원할 때만 쓰는 참고자료다.\n")+
      "\nprivate/settings.json의 값은 기본 지침에 이미 포함되어 있다. 이 묶음은 비공개로 보관한다. 계정 변경 시 이전 파일과 혼합하지 말고 다시 생성한다. 자동으로 권한을 부여하거나 등록·발송하지 않는다.\n",
    "01_이름과설명.txt": profile.name+"\n\n"+profile.description+"\n\n"+profile.starter_prompts.join("\n")+
      "\n\n이전 관찰 모델 "+profile.model.last_observed+" / "+profile.model.reasoning+" ("+profile.model.observed_on+"). 새 설치에서 선택 가능 여부와 실제 선택값을 따로 확인한다.\n\n"+profile.skills.join("\n")+"\n",
    "02_기본지침.txt": doc.studio.trim()+settingsText,
    "03_예약추가지침.txt": (active ? doc.scheduled : doc.review).trim()+"\n\n"+guard+"\n",
    "04_검토시험.md": "# 단순 응답\n\n"+profile.starter_prompts[0]+"\n\n# 파일 검토\n\n"+doc.review_prompt,
    "references/KIAT_기본지침.md": doc.instructions.trim()+settingsText,
    "references/KIAT_산업기술_정책브리프_동향워치_발행규격.md": doc.editorial,
    "references/KIAT_완료메일_발송규격.md": doc.mail,
    "references/KIAT_운영참조.md": ref,
    "private/settings.json": config,
    "private/run-state.example.json": doc.state
  };
  return files;
}

// UTF-8 names and file contents, stored entries. No external ZIP library.
function zipKit(files) {
  const utf = new TextEncoder();
  const parts = [], central = [];
  let size = 0, count = 0;
  function header(bytes) {
    const b = new Uint8Array(bytes), v = new DataView(b.buffer);
    return {b, w:(p,x)=>v.setUint16(p,x,true), d:(p,x)=>v.setUint32(p,x,true)};
  }
  function crc32(data) {
    let c = -1;
    for (const a of data) {
      c ^= a;
      for (let j=0; j<8; ++j) c = (c >>> 1) ^ ((c & 1) ? 0xedb88320 : 0);
    }
    return (c ^ -1) >>> 0;
  }
  for (const [path,text] of Object.entries(files)) {
    const name = utf.encode(path), data = text instanceof Uint8Array ? text : utf.encode(text), crc = crc32(data);
    const a = header(30), c = header(46);
    a.d(0,0x04034b50); c.d(0,0x02014b50); c.w(4,20);
    for (const [h,k] of [[a,0],[c,2]]) {
      h.w(k+4,20); h.w(k+6,0x800); h.w(k+12,0x5d96);
      h.d(k+14,crc); h.d(k+18,data.length); h.d(k+22,data.length); h.w(k+26,name.length);
    }
    c.d(42,size);
    parts.push(a.b,name,data); central.push(c.b,name);
    size += 30 + name.length + data.length; count++;
  }
  const end = header(22);
  end.d(0,0x06054b50); end.w(8,count); end.w(10,count);
  end.d(12,central.reduce((v,b)=>v+b.length,0)); end.d(16,size);
  return [...parts,...central,end.b];
}
if (typeof module !== "undefined") module.exports = {makeKit,zipKit};
