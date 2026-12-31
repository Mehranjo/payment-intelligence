const fs=require('node:fs'),assert=require('node:assert/strict');
const fields={bank:{value:'All'}};
const document={getElementById:id=>fields[id]??={}};
const code=fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0];
new Function('document',code)(document);
assert.match(fields.metrics.innerHTML,/1,000,000/);
for(const [bank,n] of Object.entries({All:13,Atlas:5,Cedar:1,Birch:6,Delta:1})){
 fields.bank.value=bank;
 fields.bank.onchange();
 assert.equal(fields.count.textContent,n+' flagged provider-hours');
 assert.equal(fields.alerts.innerHTML.split('<tr>').length-1,n);
 assert.doesNotMatch(fields.alerts.innerHTML,/NaN|undefined/);
 if(bank==='Cedar')assert.match(fields.alerts.innerHTML,/65,909.18/);
 if(bank==='Delta')assert.match(fields.alerts.innerHTML,/Traffic gap/);
}
console.log('All filters passed')
for(const name of ['All','Atlas','Birch','Cedar','Delta']){
 fields.bank.value=name; fields.bank.onchange();
 assert.equal(fields.plots.innerHTML.split('class="bar"').length-1,14);
 assert.doesNotMatch(fields.plots.innerHTML,/NaN|undefined|Infinity/);
}
assert.match(fields.plots.innerHTML,/Daily declines/);
console.log('Daily charts passed')
