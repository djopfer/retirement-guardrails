const SHEET_INPUTS = 'Inputs';
const SHEET_RESULTS = 'Results';
const SHEET_CONFIG = 'Config';

function calculateGuardrails() {
  const ss = SpreadsheetApp.getActive();
  const inputs = ss.getSheetByName(SHEET_INPUTS);
  const results = ss.getSheetByName(SHEET_RESULTS);
  const config = ss.getSheetByName(SHEET_CONFIG);
  const endpoint = String(config.getRange('B2').getValue()).trim();
  if (!endpoint) throw new Error('Enter the Python API URL in Config!B2.');

  const allocation = {
    US_Equity: Number(inputs.getRange('B8').getValue()),
    International_Equity: Number(inputs.getRange('B9').getValue()),
    US_10Y_Treasury: Number(inputs.getRange('B10').getValue()),
    T_Bill: Number(inputs.getRange('B11').getValue()),
    US_Small_Cap: Number(inputs.getRange('B12').getValue()),
    Baa_Corporate_Bond: Number(inputs.getRange('B13').getValue()),
    Real_Estate: Number(inputs.getRange('B14').getValue()),
    Gold: Number(inputs.getRange('B15').getValue())
  };
  Object.keys(allocation).forEach(k => { if (allocation[k] === 0) delete allocation[k]; });

  const payload = {
    portfolio: Number(inputs.getRange('B3').getValue()),
    years_remaining: Number(inputs.getRange('B4').getValue()),
    target_success: Number(inputs.getRange('B5').getValue()),
    lower_success: Number(inputs.getRange('B6').getValue()),
    upper_success: Number(inputs.getRange('B7').getValue()),
    expense_ratio: Number(inputs.getRange('B17').getValue()),
    allocation: allocation
  };

  const response = UrlFetchApp.fetch(endpoint.replace(/\/$/, '') + '/calculate', {
    method: 'post', contentType: 'application/json', payload: JSON.stringify(payload),
    muteHttpExceptions: true
  });
  const status = response.getResponseCode();
  const text = response.getContentText();
  if (status < 200 || status >= 300) throw new Error('API error ' + status + ': ' + text);
  const data = JSON.parse(text);

  results.getRange('B3').setValue(data.base_spending);
  results.getRange('B4').setValue(data.base_success_rate);
  results.getRange('B5').setValue(data.lower_guardrail);
  results.getRange('B6').setValue(data.lower_success_rate);
  results.getRange('B7').setValue(data.upper_guardrail);
  results.getRange('B8').setValue(data.upper_success_rate);
  results.getRange('B9').setValue(data.historical_sequences);
  results.getRange('B11').setValue(new Date());
}

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Guardrails').addItem('Calculate', 'calculateGuardrails').addToUi();
}
