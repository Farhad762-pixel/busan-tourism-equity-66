// Draft for supervisor/ethics review. Creates an unpublished form and private spreadsheet.
// No data collection or publishing occurs when run.
function createQueryCollectionDraft() {
  const props=PropertiesService.getScriptProperties();
  if(props.getProperty("QUERY_FORM_ID")) throw new Error("Draft already created: check your Google Drive.");
  const form=FormApp.create("Busan Travel Requests | Research Draft",false);
  props.setProperty("QUERY_FORM_ID",form.getId());
  form.setDescription("DRAFT — not for recruitment until approved. Imagine you are planning a visit to Busan. Write requests you would naturally enter into a travel search or recommendation service. Do not name yourself or provide contact details. Write your own requests without using a suggested answer or consulting another participant. The approved participant information and consent procedure must be added before publication.");
  form.setCollectEmail(false).setPublishingSummary(false).setAllowResponseEdits(false).setShuffleQuestions(false);
  const adult=form.addMultipleChoiceItem().setTitle("Q01. Are you aged 18 or older?").setRequired(true);
  const page=form.addPageBreakItem().setTitle("Your own travel requests");
  adult.setChoices([adult.createChoice("Yes",page),adult.createChoice("No",FormApp.PageNavigationType.SUBMIT)]);
  form.addMultipleChoiceItem().setTitle("Q02. Have you ever visited or lived in Busan?").setChoiceValues(["Never visited","Visited but never lived there","Currently or previously lived there","Prefer not to say"]).setRequired(true);
  for(let i=1;i<=3;i++){
    form.addParagraphTextItem().setTitle("Q0"+(i+2)+". Write "+(i===1?"one": "another different")+" tourist attraction request you would naturally make for a trip to Busan.").setHelpText("Use your own words. Mention the kind of experience and any genuine must-have features or constraints. Do not include personal identifiers.").setRequired(i===1);
  }
  const sheet=SpreadsheetApp.create("Busan Travel Requests — PRIVATE DRAFT");
  form.setDestination(FormApp.DestinationType.SPREADSHEET,sheet.getId());
  form.setConfirmationMessage("Thank you. This draft is for approved study procedures only.");
  console.log("FORM EDITOR: "+form.getEditUrl());
  console.log("PRIVATE SPREADSHEET: "+sheet.getUrl());
}
