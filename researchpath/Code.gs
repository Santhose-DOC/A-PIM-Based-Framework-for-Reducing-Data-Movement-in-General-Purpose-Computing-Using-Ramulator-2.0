/**
 * ResearchPath / Review 2 submission helper.
 *
 * Deploy as a Google Apps Script Web App after configuring the two
 * spreadsheet IDs in Project Settings > Script properties:
 *   PROJECT_DATABASE_ID
 *   RESEARCHPATH_DATABASE_ID
 *
 * POST JSON:
 *   { "database": "project" | "researchpath", "entry": { ... } }
 *
 * This script appends one row to the corresponding database sheet.
 * It does not create or verify Turnitin reports or conference evidence.
 */

const CONFIG = {
  project: {
    property: 'PROJECT_DATABASE_ID',
    sheet: 'Project Database',
    headers: [
      'Entry ID', 'Created At', 'Academic Year', 'Workshop', 'Team No',
      'Register Number', 'Team Members', 'Project Title', 'Mentor Name',
      'Review2 Drive Folder URL', 'Presentation URL', 'Project Report URL',
      'GitHub Repository URL', 'Video Presentation URL', 'Submission Status',
      'Notes'
    ]
  },
  researchpath: {
    property: 'RESEARCHPATH_DATABASE_ID',
    sheet: 'ResearchPath Database',
    headers: [
      'Entry ID', 'Created At', 'Academic Year', 'Program / Path', 'Team No',
      'Register Number', 'Team Members', 'Project Title', 'Mentor Name',
      'GitHub Repository URL', 'Review2 Drive Folder URL', 'Workshop2A Folder URL',
      'Corrected Full Research Paper PDF URL', 'Turnitin Similarity Report PDF URL',
      'Similarity % (mentor verified)', 'Turnitin AI Report PDF URL',
      'AI % (mentor verified)', 'Conference Submission Email Proof PDF URL',
      'CMT Submission Status', 'RP Compliance Status', 'Pending Items / Notes'
    ]
  }
};

function doGet() {
  return ContentService
    .createTextOutput(JSON.stringify({
      service: 'ResearchPath submission helper',
      status: 'ready',
      postFormat: {
        database: 'project or researchpath',
        entry: { 'field name': 'value' }
      }
    }))
    .setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  try {
    const payload = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    const key = String(payload.database || '').toLowerCase();
    if (!CONFIG[key]) throw new Error('database must be project or researchpath');

    const config = CONFIG[key];
    const spreadsheetId = PropertiesService.getScriptProperties()
      .getProperty(config.property);
    if (!spreadsheetId) throw new Error('Missing Script Property: ' + config.property);

    const spreadsheet = SpreadsheetApp.openById(spreadsheetId);
    const sheet = spreadsheet.getSheetByName(config.sheet);
    if (!sheet) throw new Error('Sheet not found: ' + config.sheet);

    if (sheet.getLastRow() === 0) {
      sheet.appendRow(config.headers);
      sheet.setFrozenRows(1);
    }

    const entry = payload.entry || {};
    const row = config.headers.map(function(header) {
      if (header === 'Entry ID') return entry[header] || Utilities.getUuid();
      if (header === 'Created At') return new Date();
      return entry[header] === undefined ? '' : entry[header];
    });
    sheet.appendRow(row);

    return jsonResponse({ ok: true, database: key, row: sheet.getLastRow() });
  } catch (error) {
    return jsonResponse({ ok: false, error: String(error.message || error) });
  }
}

function jsonResponse(data) {
  return ContentService.createTextOutput(JSON.stringify(data))
    .setMimeType(ContentService.MimeType.JSON);
}
