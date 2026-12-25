// The button puts the glasses on this tab, or takes them off.
// With "Wear them on every site" they are there from the start, and the button takes them off for a tab.
const EVERY = { id: 'every', js: ['owlglass.js'], matches: ['*://*/*'], runAt: 'document_start', allFrames: true };
const on = async () => (await chrome.scripting.getRegisteredContentScripts({ ids: ['every'] })).length > 0;

chrome.action.onClicked.addListener(tab => chrome.scripting.executeScript({ target: { tabId: tab.id, allFrames: true }, files: ['owlglass.js'] })
  .catch(() => { chrome.action.setBadgeText({ tabId: tab.id, text: 'no' }); chrome.action.setTitle({ tabId: tab.id, title: 'Browsers do not let extensions change this page' }); }));

chrome.runtime.onInstalled.addListener(async () =>
  chrome.contextMenus.create({ id: 'every', title: 'Wear them on every site', type: 'checkbox', checked: await on(), contexts: ['action'] }));

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.checked) {
    if (await chrome.permissions.request({ origins: ['*://*/*'] })) await chrome.scripting.registerContentScripts([EVERY]);
    else chrome.contextMenus.update('every', { checked: false });
  } else {
    await chrome.scripting.unregisterContentScripts({ ids: ['every'] });
    await chrome.permissions.remove({ origins: ['*://*/*'] });
  }
});
