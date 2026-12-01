// Fresh setup: creates two unpublished Google Forms and linked spreadsheets.
// No old project or existing form required. No publication or deletion.
function createBusanSurveys() {
  const p = PropertiesService.getScriptProperties();
  if (p.getProperty("FRESH_BUSAN_STARTED")) throw new Error("Already started. Check Google Drive for the drafts before running again.");
  p.setProperty("FRESH_BUSAN_STARTED","yes");
  const a = FormApp.create("Explore Busan — Travel Preferences (Draft)",false);
  a.setDescription("DRAFT — not for recruitment. University project on travel preferences. Participation is voluntary; responses may be used for academic research. Do not include names or contact details. Approved participant information and consent must be added before sharing.");
  a.setCollectEmail(false).setPublishingSummary(false).setAllowResponseEdits(false).setProgressBar(true);
  const age=a.addMultipleChoiceItem().setTitle("Q01. Are you aged 18 or older?").setRequired(true);
  const start=a.addPageBreakItem().setTitle("Your travel preferences");
  age.setChoices([age.createChoice("Yes",start),age.createChoice("No",FormApp.PageNavigationType.SUBMIT)]);
  const add=(form,q,options)=>form.addMultipleChoiceItem().setTitle(q).setChoiceValues(options).setRequired(true);
  add(a,"Q02. Have you visited or lived in Busan?",["Never visited","Visited but never lived there","Currently or previously lived there","Prefer not to say"]);
  a.addTextItem().setTitle("Q03. What would you naturally type into a travel app to find a place in Busan?").setHelpText("Optional: one short phrase in your own words. No personal information.").setRequired(false);
  a.addPageBreakItem().setTitle("Quick choices");
  add(a,"Q04. Which experience would you most like to find?",["Coastal scenery and beaches","Parks, forests or mountains","History and cultural heritage","Art and creative neighborhoods","Local food and markets","Cafes and city views","Other / no preference"]);
  add(a,"Q05. How long would you generally travel to an attraction that matches your interests?",["Under 15 minutes","15–29 minutes","30–59 minutes","60 minutes or longer","Depends on the destination"]);
  add(a,"Q06. Which type of destination would you generally prefer?",["Well-known attractions","Less well-known attractions","Both equally","No preference"]);
  add(a,"Q07. What matters most when choosing a place to visit?",["How well it matches my interests","Travel convenience","Cost","Crowding","Other / no preference"]);
  const sa=SpreadsheetApp.create("Explore Busan — Private Preference Draft Responses");
  a.setDestination(FormApp.DestinationType.SPREADSHEET,sa.getId());
  console.log("FORM A: "+a.getEditUrl());
  console.log("SHEET A: "+sa.getUrl());
  const b=FormApp.create("Explore Busan — Destination Ratings (Preview)",false);
  b.setDescription("PREVIEW ONLY — not for recruitment or research data. Read each tourist request and attraction description. Rate how well they match, not how famous the place is. You do not need to have visited. Choose Cannot judge if information is insufficient. No names or emails. Final recommendation lists and approved consent are required before real participation.");
  b.setCollectEmail(false).setPublishingSummary(false).setAllowResponseEdits(false).setProgressBar(true).setShuffleQuestions(false);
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
  const groups={"R01":["I031","I011","I002","I013","I009","I027","I019","I025","I024","I004","I033","I010","I040","I023","I008","I001","I026","I029"],"R02":["I011","I001","I019","I014","I009","I027","I024","I010","I003","I033","I029","I013","I008","I017","I004","I035","I015","I021"],"R03":["I017","I033","I027","I012","I019","I021","I003","I039","I020","I011","I015","I014","I035","I001","I041","I028","I018","I029"],"R04":["I030","I041","I014","I039","I016","I012","I018","I005","I015","I021","I006","I032","I028","I003","I007","I020","I017","I035"],"R05":["I016","I007","I032","I022","I028","I038","I005","I034","I012","I020","I036","I042","I030","I006","I039","I037","I018","I041"],"R06":["I034","I040","I005","I036","I032","I037","I007","I022","I025","I042","I006","I002","I030","I026","I023","I038","I016","I031"],"R07":["I042","I040","I002","I008","I036","I009","I022","I004","I010","I031","I025","I034","I026","I024","I013","I037","I023","I038"]};
  const byId=Object.fromEntries(rows.map(row=>[row[0],row]));
  const scale=["1 — Completely irrelevant","2 — Slightly relevant","3 — Moderately relevant","4 — Very relevant","5 — Excellent match","0 — Cannot judge"];
  const selector=b.addMultipleChoiceItem().setTitle("Select your assigned group").setRequired(true);
  const pages={};
  Object.entries(groups).forEach(([g,ids],i)=>{
    const page=b.addPageBreakItem().setTitle("Destination ratings — "+g);
    if(i>0)page.setGoToPage(FormApp.PageNavigationType.SUBMIT);
    pages[g]=page;
    ids.forEach((id,j)=>{
      const [key,q,name,district,description]=byId[id];
      b.addMultipleChoiceItem().setTitle("Q"+String(j+1).padStart(2,"0")+". "+name+" ["+key+"]").setHelpText("Tourist request: "+requests[q]+"\nLocation: "+district+"\nAbout the place: "+description+"\nHow well does this place match the request?").setChoiceValues(scale).setRequired(true);
    });
  });
  selector.setChoices(Object.keys(pages).map(g=>selector.createChoice(g,pages[g])));
  const sb=SpreadsheetApp.create("Explore Busan — Private Rating Test Responses");
  b.setDestination(FormApp.DestinationType.SPREADSHEET,sb.getId());
  b.setConfirmationMessage("Thank you for testing this questionnaire.");
  console.log("FORM B: "+b.getEditUrl());
  console.log("SHEET B: "+sb.getUrl());
  console.log("COMPLETE — both forms are unpublished.");
}
 // END OF SCRIPT
