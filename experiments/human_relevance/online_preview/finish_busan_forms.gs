// Run in the SAME Apps Script project used for createQueryCollectionDraft.
// Updates only the unpublished, empty form identified by QUERY_FORM_ID.
// Creates a separate unpublished ratings preview. Never publishes either form.
const SMART_ITEMS = {
  "I001": {
    "name": "Songjeong Beach and Jukdo Park",
    "description": "Sandy beach with shallow coastal waters and surfing activities, together with nearby Jukdo Park.",
    "district": "Haeundae-gu",
    "query": "I want to walk beside the ocean and take scenic photographs."
  },
  "I002": {
    "name": "Gwangalli Beach",
    "description": "Sandy urban beach with views of Gwangan Bridge, a coastal street, restaurants and cafes.",
    "district": "Suyeong-gu",
    "query": "I want to walk beside the ocean and take scenic photographs."
  },
  "I003": {
    "name": "Songdo Sea Cable Car and surrounding destinations",
    "description": "Coastal cable car crossing Songdo Bay, with views of the sea, rocks and greenery.",
    "district": "Seo-gu",
    "query": "I want to walk beside the ocean and take scenic photographs."
  },
  "I004": {
    "name": "Huinnyeoul Culture Village",
    "description": "Cliffside residential village with narrow coastal alleys, small houses and a coastal walking trail.",
    "district": "Yeongdo-gu",
    "query": "I want to walk beside the ocean and take scenic photographs."
  },
  "I005": {
    "name": "Haedong Yonggungsa Temple",
    "description": "Buddhist temple on a rocky coastline where the sea meets the mountains.",
    "district": "Gijang-gun",
    "query": "I want to walk beside the ocean and take scenic photographs."
  },
  "I006": {
    "name": "Hwamyeong Rose Garden and Eco Park",
    "description": "Rose garden and green recreation area with picnic and cycling opportunities.",
    "district": "Buk-gu",
    "query": "I want to spend a quiet afternoon in a green park or forest."
  },
  "I007": {
    "name": "Ahopsan Forest",
    "description": "Long-preserved woodland in Gijang with bamboo groves and forest scenery.",
    "district": "Gijang-gun",
    "query": "I want to spend a quiet afternoon in a green park or forest."
  },
  "I008": {
    "name": "Oryukdo Islets",
    "description": "Group of rocky offshore islands, designated for their geological and marine significance.",
    "district": "Nam-gu",
    "query": "I want to spend a quiet afternoon in a green park or forest."
  },
  "I009": {
    "name": "Songjeong Beach and Jukdo Park",
    "description": "Sandy beach with shallow coastal waters and surfing activities, together with nearby Jukdo Park.",
    "district": "Haeundae-gu",
    "query": "I want to spend a quiet afternoon in a green park or forest."
  },
  "I010": {
    "name": "Millak Waterside Park",
    "description": "Waterfront recreation space with views of the sea, Marine City and Gwangan Bridge.",
    "district": "Suyeong-gu",
    "query": "I want to spend a quiet afternoon in a green park or forest."
  },
  "I011": {
    "name": "Uam-dong Somak Village",
    "description": "Residential neighborhood with narrow alleys and buildings connected to Busan's colonial-era history.",
    "district": "Nam-gu",
    "query": "I want to learn about Busan's history and Korean traditions."
  },
  "I012": {
    "name": "Kangkangee Arts Village",
    "description": "Harbor neighborhood associated with ship repair, industrial heritage and community arts.",
    "district": "Yeongdo-gu",
    "query": "I want to learn about Busan's history and Korean traditions."
  },
  "I013": {
    "name": "National Memorial Museum of Forced Mobilization",
    "description": "Museum documenting forced labor and the experiences of Koreans under Japanese occupation.",
    "district": "Nam-gu",
    "query": "I want to learn about Busan's history and Korean traditions."
  },
  "I014": {
    "name": "Busan Museum",
    "description": "Museum displaying archaeological relics and exhibitions on Busan's history from prehistory to modern times.",
    "district": "Nam-gu",
    "query": "I want to learn about Busan's history and Korean traditions."
  },
  "I015": {
    "name": "Gadeokdo Island",
    "description": "Island near the Nakdong River mouth with coastal landscapes, settlements and sites associated with wartime history.",
    "district": "Gangseo-gu",
    "query": "I want to learn about Busan's history and Korean traditions."
  },
  "I016": {
    "name": "Gamcheon Culture Village",
    "description": "Hillside residential village developed through a community art project involving residents, artists and students.",
    "district": "Saha-gu",
    "query": "I want to discover a creative neighborhood with murals or public art."
  },
  "I017": {
    "name": "Ami-dong Tombstone Culture Village",
    "description": "Hillside neighborhood with narrow alleys associated with Busan's wartime refugee settlements.",
    "district": "Seo-gu",
    "query": "I want to discover a creative neighborhood with murals or public art."
  },
  "I018": {
    "name": "Bongsan Village",
    "description": "Former shipyard-worker neighborhood where vacant buildings have been reused for cafes, bookstores and regeneration projects.",
    "district": "Yeongdo-gu",
    "query": "I want to discover a creative neighborhood with murals or public art."
  },
  "I019": {
    "name": "Taejongdae drive-in theater and Yeongdo area",
    "description": "Drive-in cinema in the Taejongdae Park area, described alongside other Yeongdo destinations.",
    "district": "Yeongdo-gu",
    "query": "I want to discover a creative neighborhood with murals or public art."
  },
  "I020": {
    "name": "Huinnyeoul Culture Village",
    "description": "Cliffside residential village with narrow coastal alleys, small houses and a coastal walking trail.",
    "district": "Yeongdo-gu",
    "query": "I want to discover a creative neighborhood with murals or public art."
  },
  "I021": {
    "name": "Bosu Book Street",
    "description": "Historic alley of secondhand bookshops established during the Korean War period.",
    "district": "Jung-gu",
    "query": "I want to visit a market where I can experience local food."
  },
  "I022": {
    "name": "Daehang and Jeonggeo fishing villages",
    "description": "Coastal fishing settlements on Gadeokdo Island.",
    "district": "Gangseo-gu",
    "query": "I want to visit a market where I can experience local food."
  },
  "I023": {
    "name": "Gwangan Market",
    "description": "Neighborhood market and alleyways containing local stores in Suyeong-gu.",
    "district": "Suyeong-gu",
    "query": "I want to visit a market where I can experience local food."
  },
  "I024": {
    "name": "Haedong Yonggungsa Temple",
    "description": "Buddhist temple on a rocky coastline where the sea meets the mountains.",
    "district": "Gijang-gun",
    "query": "I want to visit a peaceful Buddhist temple."
  },
  "I025": {
    "name": "Beomeosa Temple",
    "description": "Historic Buddhist temple situated on Geumjeongsan Mountain near a valley and forested slopes.",
    "district": "Geumjeong-gu",
    "query": "I want to visit a peaceful Buddhist temple."
  },
  "I026": {
    "name": "Jangansa Temple",
    "description": "Historic Buddhist temple located at the foot of Bulgwangsan Mountain beside a valley.",
    "district": "Gijang-gun",
    "query": "I want to visit a peaceful Buddhist temple."
  },
  "I027": {
    "name": "Mahasa Temple",
    "description": "Buddhist temple reached by a forest trail; the source describes meditation and wellness programs.",
    "district": "Yeonje-gu",
    "query": "I want to visit a peaceful Buddhist temple."
  },
  "I028": {
    "name": "Busan Museum",
    "description": "Museum displaying archaeological relics and exhibitions on Busan's history from prehistory to modern times.",
    "district": "Nam-gu",
    "query": "I want to visit a museum and learn something about the city."
  },
  "I029": {
    "name": "Busan Modern & Contemporary History Museum, annex",
    "description": "Museum annex in a former colonial-era building connected with Busan's modern history.",
    "district": "Jung-gu",
    "query": "I want to visit a museum and learn something about the city."
  },
  "I030": {
    "name": "Busan Modern & Contemporary History Museum, main building",
    "description": "Museum exploring Busan's modern and contemporary history, including the city's industrial and commercial development.",
    "district": "Jung-gu",
    "query": "I want to visit a museum and learn something about the city."
  },
  "I031": {
    "name": "Busan Citizens Park History Museum",
    "description": "Museum with exhibits and videos about the history of Busan Citizens Park and the city's modern past.",
    "district": "Busanjin-gu",
    "query": "I want to visit a museum and learn something about the city."
  },
  "I032": {
    "name": "Kangkangee Arts Village",
    "description": "Harbor neighborhood associated with ship repair, industrial heritage and community arts.",
    "district": "Yeongdo-gu",
    "query": "I want to visit a museum and learn something about the city."
  },
  "I033": {
    "name": "Haedong Yonggungsa Temple",
    "description": "Buddhist temple on a rocky coastline where the sea meets the mountains.",
    "district": "Gijang-gun",
    "query": "I want to find a cafe with an attractive view and a relaxing atmosphere."
  },
  "I034": {
    "name": "Hocheon Village",
    "description": "Hillside residential neighborhood with alleyways, clustered houses and street lamps visible at night.",
    "district": "Busanjin-gu",
    "query": "I want to find a cafe with an attractive view and a relaxing atmosphere."
  },
  "I035": {
    "name": "Yongdusan Park",
    "description": "Central urban park with tree-lined paths and Busan Tower.",
    "district": "Jung-gu",
    "query": "I want to find a cafe with an attractive view and a relaxing atmosphere."
  },
  "I036": {
    "name": "Hwangnyeongsan Viewing Lounge",
    "description": "Mountain viewing facility overlooking Busan, with surrounding forest trails and city views.",
    "district": "Nam-gu",
    "query": "I want to find a cafe with an attractive view and a relaxing atmosphere."
  },
  "I037": {
    "name": "International Coffee Museum",
    "description": "Exhibition space displaying coffee machines and equipment from different countries; source district needs checking.",
    "district": "District unconfirmed",
    "query": "I want to find a cafe with an attractive view and a relaxing atmosphere."
  },
  "I038": {
    "name": "Hocheon Village",
    "description": "Hillside residential neighborhood with alleyways, clustered houses and street lamps visible at night.",
    "district": "Busanjin-gu",
    "query": "I want to enjoy a scenic evening view of the city."
  },
  "I039": {
    "name": "Haedong Yonggungsa Temple",
    "description": "Buddhist temple on a rocky coastline where the sea meets the mountains.",
    "district": "Gijang-gun",
    "query": "I want to enjoy a scenic evening view of the city."
  },
  "I040": {
    "name": "Millak Waterside Park",
    "description": "Waterfront recreation space with views of the sea, Marine City and Gwangan Bridge.",
    "district": "Suyeong-gu",
    "query": "I want to enjoy a scenic evening view of the city."
  },
  "I041": {
    "name": "Amisan Observatory",
    "description": "Observation facility overlooking the Nakdong River estuary, coastal sandbanks and bird habitats.",
    "district": "Saha-gu",
    "query": "I want to enjoy a scenic evening view of the city."
  },
  "I042": {
    "name": "Yongdusan Park",
    "description": "Central urban park with tree-lined paths and Busan Tower.",
    "district": "Jung-gu",
    "query": "I want to enjoy a scenic evening view of the city."
  }
};
const SMART_GROUPS = {
  "R01": [
    "I031",
    "I011",
    "I002",
    "I013",
    "I009",
    "I027",
    "I019",
    "I025",
    "I024",
    "I004",
    "I033",
    "I010",
    "I040",
    "I023",
    "I008",
    "I001",
    "I026",
    "I029"
  ],
  "R02": [
    "I011",
    "I001",
    "I019",
    "I014",
    "I009",
    "I027",
    "I024",
    "I010",
    "I003",
    "I033",
    "I029",
    "I013",
    "I008",
    "I017",
    "I004",
    "I035",
    "I015",
    "I021"
  ],
  "R03": [
    "I017",
    "I033",
    "I027",
    "I012",
    "I019",
    "I021",
    "I003",
    "I039",
    "I020",
    "I011",
    "I015",
    "I014",
    "I035",
    "I001",
    "I041",
    "I028",
    "I018",
    "I029"
  ],
  "R04": [
    "I030",
    "I041",
    "I014",
    "I039",
    "I016",
    "I012",
    "I018",
    "I005",
    "I015",
    "I021",
    "I006",
    "I032",
    "I028",
    "I003",
    "I007",
    "I020",
    "I017",
    "I035"
  ],
  "R05": [
    "I016",
    "I007",
    "I032",
    "I022",
    "I028",
    "I038",
    "I005",
    "I034",
    "I012",
    "I020",
    "I036",
    "I042",
    "I030",
    "I006",
    "I039",
    "I037",
    "I018",
    "I041"
  ],
  "R06": [
    "I034",
    "I040",
    "I005",
    "I036",
    "I032",
    "I037",
    "I007",
    "I022",
    "I025",
    "I042",
    "I006",
    "I002",
    "I030",
    "I026",
    "I023",
    "I038",
    "I016",
    "I031"
  ],
  "R07": [
    "I042",
    "I040",
    "I002",
    "I008",
    "I036",
    "I009",
    "I022",
    "I004",
    "I010",
    "I031",
    "I025",
    "I034",
    "I026",
    "I024",
    "I013",
    "I037",
    "I023",
    "I038"
  ]
};
const SMART_SCALE = ["1 — Completely irrelevant","2 — Slightly relevant","3 — Moderately relevant","4 — Very relevant","5 — Excellent match","0 — Cannot judge"];
function finishBusanForms() {
  const p=PropertiesService.getScriptProperties();
  const id=p.getProperty("QUERY_FORM_ID");
  if(!id) throw new Error("Use the SAME Apps Script project as before.");
  const form=FormApp.openById(id);
  if(form.isPublished() || form.getResponses().length>0) throw new Error("Form is published or has responses; no changes made.");
  if(!p.getProperty("SMART_PREF_DONE")){
    const previous=form.getItems();
    const old=previous.filter(x=>/^Q0[345]\./.test(x.getTitle())&&x.getType()===FormApp.ItemType.PARAGRAPH_TEXT);
    if(old.length!==3 || previous.length!==6) throw new Error("Existing question layout differs; no changes made.");
    // Retain Q01 adult eligibility branching and Q02 Busan familiarity.
    old.reverse().forEach(x=>form.deleteItem(x));
    form.setTitle("Explore Busan — University Project");
    form.setDescription("DRAFT — not yet approved for participation. Imagine planning a trip to Busan. Choose answers based on your interests. Participation is voluntary and answers may be used for academic research. Do not provide names or contact details. Approved participant information and consent must be added before sharing.");
    form.setProgressBar(true);
    form.addTextItem().setTitle("Q03. What would you naturally type into a travel app to find a place to visit in Busan?").setHelpText("Optional: one short phrase in your own words, before viewing the choices below. Do not enter personal details.").setRequired(false);
    form.addPageBreakItem().setTitle("Quick travel preferences");
    const questions=[
      ["Q04. Which type of experience would you most like to find in Busan?",["Coastal scenery and beaches","Parks, forests or mountains","History and cultural heritage","Art and creative neighborhoods","Local food and markets","Cafes and city views","Other / no preference"]],
      ["Q05. What travel time would you generally accept for a destination that matches your interests?",["Under 15 minutes","15–29 minutes","30–59 minutes","60 minutes or longer","Depends on the destination"]],
      ["Q06. Which type of destination would you generally prefer?",["Well-known attractions","Less well-known attractions","Both equally","No preference"]],
      ["Q07. What matters most when you choose a place to visit?",["How well it matches my interests","Travel convenience","Cost","Crowding","Other / no preference"]]
    ];
    questions.forEach(([q,opts])=>form.addMultipleChoiceItem().setTitle(q).setChoiceValues(opts).setRequired(true));
    form.setConfirmationMessage("Thank you for testing the questionnaire.");
    p.setProperty("SMART_PREF_DONE","yes");
  }
  console.log("FORM A — EDITOR: "+form.getEditUrl());
  let rate;
  const existing=p.getProperty("SMART_RATING_ID");
  if(existing){
    rate=FormApp.openById(existing);
  }else{
    rate=FormApp.create("Explore Busan — Destination Ratings (Draft)",false);
    p.setProperty("SMART_RATING_ID",rate.getId());
    rate.setDescription("PREVIEW ONLY — not for research recruitment. Imagine helping a tourist choose a place in Busan. Read the request and the attraction information. Rate how well they match, not the popularity of the attraction. You do not need to know the place. Choose Cannot judge if the information is insufficient. No names or emails. Approved consent and final recommendation lists are required before real participation.");
    rate.setCollectEmail(false).setPublishingSummary(false).setAllowResponseEdits(false).setShuffleQuestions(false).setProgressBar(true);
    const selector=rate.addMultipleChoiceItem().setTitle("Select your assigned group").setRequired(true);
    const pages={};
    Object.entries(SMART_GROUPS).forEach(([g,ids],idx)=>{
      const page=rate.addPageBreakItem().setTitle("Destination ratings — "+g);
      if(idx>0)page.setGoToPage(FormApp.PageNavigationType.SUBMIT);
      pages[g]=page;
      ids.forEach((id,i)=>{
        const a=SMART_ITEMS[id];
        rate.addMultipleChoiceItem().setTitle("Q"+String(i+1).padStart(2,"0")+" · "+a.name+" ["+id+"]").setHelpText("Tourist request: "+a.query+"\nLocation: "+a.district+"\nAbout the place: "+a.description+"\nHow well does this place match the request?").setChoiceValues(SMART_SCALE).setRequired(true);
      });
    });
    selector.setChoices(Object.keys(pages).map(g=>selector.createChoice(g,pages[g])));
    const sheet=SpreadsheetApp.create("Explore Busan — PRIVATE TEST RATINGS");
    rate.setDestination(FormApp.DestinationType.SPREADSHEET,sheet.getId());
    rate.setConfirmationMessage("Thank you for testing the questionnaire.");
    p.setProperty("SMART_RATING_COMPLETE","yes");
  }
  if(!p.getProperty("SMART_RATING_COMPLETE"))throw new Error("Rating preview setup incomplete. Inspect draft before retrying.");
  console.log("FORM B — EDITOR: "+rate.getEditUrl());
  console.log("Both drafts remain unpublished. Do not collect research responses until approved.");
}
