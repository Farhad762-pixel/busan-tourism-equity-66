// SINGLE GOOGLE FORM + PRIVATE RESPONSE SHEET — usability draft only.
// Use a NEW Apps Script project. No old forms deleted or changed.
function createExploreBusan() {
  const p=PropertiesService.getScriptProperties();
  if(p.getProperty("BUSAN_FORM")) { console.log("Existing draft: "+FormApp.openById(p.getProperty("BUSAN_FORM")).getEditUrl()); return; }
  const f=FormApp.create("Explore Busan — Travel Choices (Draft)",false);
  p.setProperty("BUSAN_FORM",f.getId());
  console.log("FORM EDITOR: "+f.getEditUrl());
  f.setDescription("DRAFT — not for recruitment. University project about Busan travel recommendations. Participation is voluntary; answers may be used for academic research. No name or email is requested. Approved participant information, contact, retention and consent details must be finalized before publication.");
  f.setCollectEmail(false).setPublishingSummary(false).setAllowResponseEdits(false).setProgressBar(true).setShuffleQuestions(false);
  const add=(title,options)=>f.addMultipleChoiceItem().setTitle(title).setChoiceValues(options).setRequired(true);
  const gate=f.addMultipleChoiceItem().setTitle("Are you aged 18 or older and willing to participate after reading the study information?").setRequired(true);
  const start=f.addPageBreakItem().setTitle("Begin");
  gate.setChoices([gate.createChoice("Yes",start),gate.createChoice("No",FormApp.PageNavigationType.SUBMIT)]);
  const group=f.addMultipleChoiceItem().setTitle("Select the group code sent to you").setRequired(true);
  const requests=["I want to walk beside the ocean and take scenic photographs.","I want to spend a quiet afternoon in a green park or forest.","I want to learn about Busan's history and Korean traditions.","I want to discover a creative neighborhood with murals or public art.","I want to visit a market where I can experience local food.","I want to visit a peaceful Buddhist temple.","I want to visit a museum and learn something about the city.","I want to find a cafe with an attractive view and a relaxing atmosphere.","I want to enjoy a scenic evening view of the city."];
  const rows=[
["I001",0,"Songjeong Beach and Jukdo Park","Haeundae-gu","Sandy beach with shallow coastal waters and surfing activities, together with nearby Jukdo Park."],
["I002",0,"Gwangalli Beach","Suyeong-gu","Sandy urban beach with views of Gwangan Bridge, a coastal street, restaurants and cafes."],
["I003",0,"Songdo Sea Cable Car and surrounding destinations","Seo-gu","Coastal cable car crossing Songdo Bay, with views of the sea, rocks and greenery."],
["I004",0,"Huinnyeoul Culture Village","Yeongdo-gu","Cliffside residential village with narrow coastal alleys, small houses and a coastal walking trail."],
["I005",0,"Haedong Yonggungsa Temple","Gijang-gun","Buddhist temple on a rocky coastline where the sea meets the mountains."],
["I006",1,"Hwamyeong Rose Garden and Eco Park","Buk-gu","Rose garden and green recreation area with picnic and cycling opportunities."],
["I007",1,"Ahopsan Forest","Gijang-gun","Long-preserved woodland in Gijang with bamboo groves and forest scenery."],
["I008",1,"Oryukdo Islets","Nam-gu","Group of rocky offshore islands, designated for their geological and marine significance."],
["I009",1,"Songjeong Beach and Jukdo Park","Haeundae-gu","Sandy beach with shallow coastal waters and surfing activities, together with nearby Jukdo Park."],
["I010",1,"Millak Waterside Park","Suyeong-gu","Waterfront recreation space with views of the sea, Marine City and Gwangan Bridge."],
["I011",2,"Uam-dong Somak Village","Nam-gu","Residential neighborhood with narrow alleys and buildings connected to Busan's colonial-era history."],
["I012",2,"Kangkangee Arts Village","Yeongdo-gu","Harbor neighborhood associated with ship repair, industrial heritage and community arts."],
["I013",2,"National Memorial Museum of Forced Mobilization","Nam-gu","Museum documenting forced labor and the experiences of Koreans under Japanese occupation."],
["I014",2,"Busan Museum","Nam-gu","Museum displaying archaeological relics and exhibitions on Busan's history from prehistory to modern times."],
["I015",2,"Gadeokdo Island","Gangseo-gu","Island near the Nakdong River mouth with coastal landscapes, settlements and sites associated with wartime history."],
["I016",3,"Gamcheon Culture Village","Saha-gu","Hillside residential village developed through a community art project involving residents, artists and students."],
["I017",3,"Ami-dong Tombstone Culture Village","Seo-gu","Hillside neighborhood with narrow alleys associated with Busan's wartime refugee settlements."],
["I018",3,"Bongsan Village","Yeongdo-gu","Former shipyard-worker neighborhood where vacant buildings have been reused for cafes, bookstores and regeneration projects."],
["I019",3,"Taejongdae drive-in theater and Yeongdo area","Yeongdo-gu","Drive-in cinema in the Taejongdae Park area, described alongside other Yeongdo destinations."],
["I020",3,"Huinnyeoul Culture Village","Yeongdo-gu","Cliffside residential village with narrow coastal alleys, small houses and a coastal walking trail."],
["I021",4,"Bosu Book Street","Jung-gu","Historic alley of secondhand bookshops established during the Korean War period."],
["I022",4,"Daehang and Jeonggeo fishing villages","Gangseo-gu","Coastal fishing settlements on Gadeokdo Island."],
["I023",4,"Gwangan Market","Suyeong-gu","Neighborhood market and alleyways containing local stores in Suyeong-gu."],
["I024",5,"Haedong Yonggungsa Temple","Gijang-gun","Buddhist temple on a rocky coastline where the sea meets the mountains."],
["I025",5,"Beomeosa Temple","Geumjeong-gu","Historic Buddhist temple situated on Geumjeongsan Mountain near a valley and forested slopes."],
["I026",5,"Jangansa Temple","Gijang-gun","Historic Buddhist temple located at the foot of Bulgwangsan Mountain beside a valley."],
["I027",5,"Mahasa Temple","Yeonje-gu","Buddhist temple reached by a forest trail; the source describes meditation and wellness programs."],
["I028",6,"Busan Museum","Nam-gu","Museum displaying archaeological relics and exhibitions on Busan's history from prehistory to modern times."],
["I029",6,"Busan Modern & Contemporary History Museum, annex","Jung-gu","Museum annex in a former colonial-era building connected with Busan's modern history."],
["I030",6,"Busan Modern & Contemporary History Museum, main building","Jung-gu","Museum exploring Busan's modern and contemporary history, including the city's industrial and commercial development."],
["I031",6,"Busan Citizens Park History Museum","Busanjin-gu","Museum with exhibits and videos about the history of Busan Citizens Park and the city's modern past."],
["I032",6,"Kangkangee Arts Village","Yeongdo-gu","Harbor neighborhood associated with ship repair, industrial heritage and community arts."],
["I033",7,"Haedong Yonggungsa Temple","Gijang-gun","Buddhist temple on a rocky coastline where the sea meets the mountains."],
["I034",7,"Hocheon Village","Busanjin-gu","Hillside residential neighborhood with alleyways, clustered houses and street lamps visible at night."],
["I035",7,"Yongdusan Park","Jung-gu","Central urban park with tree-lined paths and Busan Tower."],
["I036",7,"Hwangnyeongsan Viewing Lounge","Nam-gu","Mountain viewing facility overlooking Busan, with surrounding forest trails and city views."],
["I037",7,"International Coffee Museum","District unconfirmed","Exhibition space displaying coffee machines and equipment from different countries; source district needs checking."],
["I038",8,"Hocheon Village","Busanjin-gu","Hillside residential neighborhood with alleyways, clustered houses and street lamps visible at night."],
["I039",8,"Haedong Yonggungsa Temple","Gijang-gun","Buddhist temple on a rocky coastline where the sea meets the mountains."],
["I040",8,"Millak Waterside Park","Suyeong-gu","Waterfront recreation space with views of the sea, Marine City and Gwangan Bridge."],
["I041",8,"Amisan Observatory","Saha-gu","Observation facility overlooking the Nakdong River estuary, coastal sandbanks and bird habitats."],
["I042",8,"Yongdusan Park","Jung-gu","Central urban park with tree-lined paths and Busan Tower."]
  ];
  const plan={"G01":{"ratings":["I014","I016","I037","I020","I017","I007","I011","I041","I021","I006","I039","I034","I025"],"extra":"I014"},"G02":{"ratings":["I033","I007","I041","I040","I021","I028","I014","I009","I016","I037","I011","I025","I006"],"extra":"I007"},"G03":{"ratings":["I041","I040","I007","I023","I035","I009","I025","I028","I024","I033","I006","I031","I014"],"extra":"I041"},"G04":{"ratings":["I031","I024","I009","I040","I033","I030","I036","I028","I023","I026","I022","I012","I035"],"extra":"I031"},"G05":{"ratings":["I023","I030","I001","I012","I024","I031","I035","I022","I036","I013","I026","I029","I005"],"extra":"I023"},"G06":{"ratings":["I001","I019","I036","I012","I005","I002","I029","I027","I013","I022","I026","I038","I030"],"extra":"I027"},"G07":{"ratings":["I005","I001","I029","I019","I042","I032","I013","I002","I038","I027","I003","I004"],"extra":"I029"},"G08":{"ratings":["I004","I003","I008","I018","I032","I027","I015","I019","I010","I038","I042","I002"],"extra":"I004"},"G09":{"ratings":["I032","I003","I015","I020","I008","I034","I004","I039","I017","I018","I010","I042"],"extra":"I039"},"G10":{"ratings":["I017","I008","I039","I010","I020","I021","I016","I037","I011","I034","I018","I015"],"extra":"I017"}};
  const lookup=Object.fromEntries(rows.map(r=>[r[0],r]));
  const relevance=["1 — Completely irrelevant","2 — Slightly relevant","3 — Moderately relevant","4 — Very relevant","5 — Excellent match","0 — Cannot judge"];
  const pages={};
  const details=id=>{const r=lookup[id];return "Travel request: "+requests[r[1]]+"\nDestination: "+r[2]+" ("+r[3]+")\nAbout: "+r[4];};
  Object.entries(plan).forEach(([g,v])=>{
    pages[g]=f.addPageBreakItem().setTitle("Destination matching");
    v.ratings.forEach((id,i)=>add("Q"+String(i+1).padStart(2,"0")+". "+lookup[id][2]+" — How well does it match? ["+g+"/"+id+"]",relevance).setHelpText(details(id)));
    add("Before today, how familiar were you with "+lookup[v.extra][2]+"? ["+g+"/"+v.extra+"]",["Never heard of it","Heard of it but never visited","Visited before","Not sure"]).setHelpText(details(v.extra));
    add("If you were the traveler described here, how likely would you be to consider visiting "+lookup[v.extra][2]+"? ["+g+"/"+v.extra+"]",["1 — Very unlikely","2 — Unlikely","3 — Neither likely nor unlikely","4 — Likely","5 — Very likely","0 — Cannot judge"]).setHelpText(details(v.extra));
  });
  group.setChoices(Object.keys(pages).map(g=>group.createChoice(g,pages[g])));
  const end=f.addPageBreakItem().setTitle("A few quick choices");
  Object.values(pages).slice(1).forEach(page=>page.setGoToPage(end));
  add("Have you visited or lived in Busan?",["Never visited","Visited but never lived there","Currently or previously lived there","Prefer not to say"]);
  add("Which kind of destination would you generally prefer?",["Well-known attractions","Less well-known attractions","Both equally","No preference"]);
  add("How long would you generally travel for a place that matches your interests?",["Under 15 minutes","15–29 minutes","30–59 minutes","60 minutes or longer","Depends on the destination"]);
  add("Was the information sufficient to judge the destinations?",["All or almost all","Most","Only some","Almost none"]);
  const s=SpreadsheetApp.create("Explore Busan — PRIVATE Draft Responses");
  const map=s.getSheets()[0];map.setName("Assignment key");
  map.getRange(1,1,1,3).setValues([["Group","Relevance item IDs","Secondary item"]]);
  map.getRange(2,1,10,3).setValues(Object.entries(plan).map(([g,v])=>[g,v.ratings.join(", "),v.extra]));
  f.setDestination(FormApp.DestinationType.SPREADSHEET,s.getId());
  f.setConfirmationMessage("Thank you for your time!");
  console.log("RESULTS SHEET: "+s.getUrl());
  console.log("COMPLETE — unpublished draft, not for recruitment.");
}
// END OF SCRIPT
