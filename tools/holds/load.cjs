const fs = require('fs'), path = require('path').join(__dirname, '..', '..', 'src') + '/';
const src = ['i18n.js', 'data.js', 'core.js'].map(f => fs.readFileSync(path + f, 'utf8')).join('\n') + '\nmodule.exports = { ZK, ZK_DATA };';
const m = { exports: {} }; new Function('module', 'navigator', 'document', src)(m, { languages: ['en'] }, {});
module.exports = m.exports;
