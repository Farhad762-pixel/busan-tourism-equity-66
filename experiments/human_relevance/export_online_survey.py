#!/usr/bin/env python3
"""Export a single-link Google Apps Script web app from the private survey pool."""
import argparse
import csv
import json
import secrets
from collections import defaultdict
from pathlib import Path

def read_csv(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{box-sizing:border-box}body{margin:0;background:#f2f5f5;color:#193534;font:16px system-ui,sans-serif}main{max-width:680px;margin:auto;padding:18px}header,.card{background:white;border:1px solid #d7e4df;border-radius:18px;padding:22px;margin:12px 0}header{background:#164f51;color:white}h1{font-size:28px;margin:10px 0}h2{font-size:23px;line-height:1.25}h3{font-size:14px;text-transform:uppercase;letter-spacing:.05em;color:#447373}p{line-height:1.5}small{font-size:13px}input[type=text]{width:100%;padding:14px;border:1px solid #a9bdb8;border-radius:10px;font:inherit}button{cursor:pointer;font:inherit;padding:13px 16px;border:1px solid #b9d0ca;border-radius:12px;background:white;color:#154e4d}button.primary{background:#17665e;color:white;border-color:#17665e}button:disabled{opacity:.5;cursor:default}.buttons{display:flex;gap:10px;justify-content:space-between;margin-top:18px}.options{display:grid;gap:8px}.option{text-align:left}.option.selected{background:#d7eee7;border:2px solid #17665e}.track{height:9px;background:#d9e9e3;border-radius:99px;overflow:hidden}.fill{height:100%;background:#21856e}.photo{width:100%;max-height:300px;object-fit:cover;border-radius:12px}.note{font-size:13px;color:#496765}.warn{background:#fff3cd;padding:12px;border-radius:10px;color:#684d0b}.place{padding:12px;background:#edf5f2;border-radius:12px}.hidden{display:none}[role=status]{margin-top:12px;white-space:pre-wrap}
</style></head><body><main><header><small>BUSAN TOURISM · UNDERGRADUATE RESEARCH</small><h1>What would you visit?</h1><p>Help evaluate how well tourist attractions match visitors' interests.</p></header>
<div id="mode" class="warn hidden"></div><div id="start" class="card"><h2>Welcome</h2><p>Enter the private participant code provided by the researcher.</p><input id="token" type="text" autocomplete="off" placeholder="Participant code" maxlength="40"><p><button id="startButton" class="primary" onclick="start()">Open my survey</button></p><p id="startStatus" role="status"></p></div>
<div id="consent" class="card hidden"><h2>Before you begin</h2><p>Read the approved participant information provided separately. Participation is voluntary. You may stop at any time. Do not enter your name, contact details or other identifying information. The researcher receives your assigned code and ratings; the return process is not necessarily anonymous.</p><label><input id="agree" type="checkbox"> I am at least 18, have read the participant information, and voluntarily agree to take part.</label><p><button class="primary" onclick="begin()">Continue</button></p></div>
<div id="survey" class="hidden"><div class="card"><div id="count"></div><div class="track"><div id="progress" class="fill"></div></div></div><div class="card"><h3>Tourist request</h3><h2 id="query"></h2><h3>Recommended attraction</h3><img id="photo" class="photo hidden" alt=""><div class="place"><h2 id="name"></h2><p id="district"></p><p id="description"></p><small id="credit"></small></div><h3>How well does this place match the request?</h3><div class="options" id="options"></div><p class="note">Judge only relevance, not popularity, economic benefit or travel time. Choose Cannot judge if information is insufficient.</p><div class="buttons"><button onclick="back()" id="back">Previous</button><button class="primary" onclick="next()" id="next">Next</button></div><p id="status" role="status"></p></div></div><div id="done" class="card hidden"><h2>Thank you!</h2><p id="doneText"></p></div></main><script>
let token='',items=[],answers={},i=0,preview=false;const $=id=>document.getElementById(id), show=(id,on)=>$(id).classList.toggle('hidden',!on);
const labels=[[1,'1 — Completely irrelevant'],[2,'2 — Slightly relevant'],[3,'3 — Moderately relevant'],[4,'4 — Very relevant'],[5,'5 — Excellent match'],[0,'Cannot judge']];
function start(){token=$('token').value.trim();$('startButton').disabled=true;$('startStatus').textContent='Loading...';google.script.run.withSuccessHandler(data=>{items=data.items;preview=data.preview;show('mode',preview);$('mode').textContent='PREVIEW ONLY — test responses are not research evidence.';show('start',false);show('consent',true);}).withFailureHandler(e=>{$('startStatus').textContent=e.message;$('startButton').disabled=false;}).getSurvey(token);}
function begin(){if(!$('agree').checked){alert('Please confirm the acknowledgement or close the survey.');return;}show('consent',false);show('survey',true);render();}
function render(){const a=items[i];$('count').textContent='Question '+(i+1)+' of '+items.length+' · '+Object.keys(answers).length+' answered';$('progress').style.width=(100*Object.keys(answers).length/items.length)+'%';$('query').textContent=a.query;$('name').textContent=a.name;$('district').textContent=a.district;$('description').textContent=a.description||'No further description is available.';$('credit').textContent=a.credit||'';show('photo',!!a.photo);if(a.photo){$('photo').alt=a.name;$('photo').src=a.photo;}else{$('photo').removeAttribute('src');}$('options').replaceChildren();for(const [value,label] of labels){const b=document.createElement('button');b.textContent=label;b.className='option'+(answers[a.item_id]===value?' selected':'');b.onclick=()=>{answers[a.item_id]=value;render();};$('options').appendChild(b);}$('back').disabled=i===0;$('next').disabled=!(a.item_id in answers);$('next').textContent=i===items.length-1?'Submit survey':'Next';$('status').textContent='';}
function back(){if(i>0){i--;render();}}
function next(){if(!(items[i].item_id in answers))return;if(i<items.length-1){i++;render();window.scrollTo(0,0);return;}if(Object.keys(answers).length!==items.length)return;$('next').disabled=true;$('back').disabled=true;$('status').textContent='Submitting...';google.script.run.withSuccessHandler(()=>{show('survey',false);show('done',true);$('doneText').textContent=preview?'Test response saved to the private preview spreadsheet.':'Your response was submitted successfully.';}).withFailureHandler(e=>{$('status').textContent=e.message;$('next').disabled=false;$('back').disabled=false;}).submitSurvey(token,answers,true);}
</script></body></html>"""
SERVER = r"""
function setup() {
  const p=PropertiesService.getScriptProperties();
  if(p.getProperty('SHEET_ID')) throw Error('Already configured. Open the existing spreadsheet or start a new Apps Script project.');
  const ss=SpreadsheetApp.create(PREVIEW?'Busan survey — PREVIEW ONLY':'Busan survey — PRIVATE responses');
  const tab=ss.getSheets()[0];tab.setName('Submissions');tab.appendRow(['timestamp_utc','reviewer_id','preview','consent_acknowledged','ratings_json']);
  p.setProperty('SHEET_ID',ss.getId());
  console.log('Private spreadsheet: '+ss.getUrl());
}
function doGet(){return HtmlService.createHtmlOutput(PAGE).setTitle('Busan Tourism Research');}
function getSurvey(token) {
  const a=ASSIGNMENTS[token];
  if(!Object.prototype.hasOwnProperty.call(ASSIGNMENTS,token)||!a)throw Error('Invalid participant code.');
  return {preview:PREVIEW,items:a.items};
}
function submitSurvey(token,answers,consent) {
  if(!Object.prototype.hasOwnProperty.call(ASSIGNMENTS,token)||!consent)throw Error('Invalid code or consent acknowledgement.');
  const a=ASSIGNMENTS[token];
  if(!answers||Object.keys(answers).length!==a.items.length)throw Error('Please answer every question.');
  const ratings=a.items.map(item=>{const v=answers[item.item_id];if(!Number.isInteger(v)||v<0||v>5)throw Error('Invalid rating.');return {item_id:item.item_id,rating:v};});
  const lock=LockService.getScriptLock();lock.waitLock(30000);
  try{
    const id=PropertiesService.getScriptProperties().getProperty('SHEET_ID');
    if(!id)throw Error('Researcher must run setup first.');
    const sheet=SpreadsheetApp.openById(id).getSheetByName('Submissions');
    const rows=sheet.getLastRow()>1?sheet.getRange(2,2,sheet.getLastRow()-1,1).getValues():[];
    if(rows.some(r=>r[0]===a.reviewer))throw Error('This participant code has already submitted a response.');
    sheet.appendRow([new Date().toISOString(),a.reviewer,PREVIEW,true,JSON.stringify(ratings)]);
    SpreadsheetApp.flush();
    return {ok:true};
  }finally{lock.releaseLock();}
}
"""
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--survey",type=Path,required=True)
    p.add_argument("--approved-photos",type=Path,help="Optional private CSV attraction_id,photo_url,credit; only rights-cleared HTTPS photos; complete coverage required.")
    p.add_argument("--approved-final",action="store_true",help="Use only after supervisor/ethics review, final rankings and approved participant information.")
    args=p.parse_args()
    private=args.survey/"researcher_only"
    manifest=json.loads((private/"manifest.json").read_text())
    preview=manifest["status"]=="PREVIEW_NOT_RESEARCH"
    if not preview and not args.approved_final: p.error("Final survey export requires explicit approval confirmation.")
    items={r["item_id"]:r for r in read_csv(private/"items.csv")}
    photos={}
    if args.approved_photos:
        photos={r["attraction_id"]:r for r in read_csv(args.approved_photos)}
        if any(a["attraction_id"] not in photos or not photos[a["attraction_id"]]["photo_url"].startswith("https://") or not photos[a["attraction_id"]]["credit"].strip() for a in items.values()):
            p.error("Provide rights-cleared photos and credits for every attraction, or omit the photo file.")
    groups=defaultdict(list)
    for a in read_csv(private/"assignments.csv"):
        item=items[a["item_id"]]
        view={k:item[k] for k in ("item_id","query","name","district","description")}
        if photos:
            photo=photos[item["attraction_id"]]
            view.update(photo=photo["photo_url"],credit=photo["credit"])
        groups[a["reviewer_id"]].append(view)
    if set(groups)!={f"R{i:02}" for i in range(1,8)}:p.error("Expected seven reviewer groups")
    codes={secrets.token_urlsafe(9):{"reviewer":reviewer,"items":rows} for reviewer,rows in sorted(groups.items())}
    out=args.survey/"online";out.mkdir(exist_ok=False)
    code="const PREVIEW="+json.dumps(preview)+";\nconst ASSIGNMENTS="+json.dumps(codes,ensure_ascii=True)+";\nconst PAGE="+json.dumps(HTML,ensure_ascii=True)+";\n"+SERVER
    (out/"Code.gs").write_text(code,encoding="utf-8")
    with (out/"PRIVATE_participant_codes.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f);w.writerow(["reviewer_id","participant_code"]);w.writerows((v["reviewer"],k) for k,v in codes.items())
    print("Created",out/"Code.gs","and PRIVATE_participant_codes.csv")
    print("Keep both private. Paste Code.gs into script.google.com, run setup, then deploy as a web app.")
if __name__=="__main__":
    main()
