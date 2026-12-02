"""Regression checks for upgrade metadata and progressive disclosure using JavaScriptCore."""
from pathlib import Path
import subprocess
import tempfile
import shutil

source = (Path(__file__).resolve().parents[1] / 'index.html').read_text().split('<script>')[1].split('</script>')[0]
prefix = '''
var navigator={language:'zh'};
function element(){var markup='';var e={hidden:false,textContent:'',style:{},dataset:{},setAttribute:function(){},children:[],classList:{toggle:function(){}},append:function(){this.children.push.apply(this.children,arguments)},querySelector:function(){return element()},querySelectorAll:function(){return []}};Object.defineProperty(e,'innerHTML',{get:function(){return markup},set:function(v){markup=v;this.children=[]}});return e}
var nodes={};var document={documentElement:{},getElementById:function(id){return nodes[id]||(nodes[id]=element())},createElement:element};
var localStorage={getItem:function(){return null},setItem:function(){}};var performance={now:function(){return 0}};
'''
test = '''
const drawMemory = renderStoryLog;
render=()=>{};toast=()=>{};save=()=>{};polishUpgradeCards=()=>{};renderStoryLog=()=>{};updateWorldDataView=()=>{};
function check(v,m){if(!v)throw Error(m)}
function content(e){return e.textContent+e.innerHTML+e.children.map(content).join('')}
function draw(tab){s.upgradeTab=tab;renderUpgrades();return content($('upgradeList'))}
function resources(){renderResources();return $('resourceRows').innerHTML}
s=fresh();s.mode='growth';s.runThoughts=49;renderGoalHud();check(nodes.goalTitle.textContent==='让念头成形'&&nodes.goalDetail.textContent.includes('50'),'goal before 50');s.dismissedGuide=nodes.guideToggle.dataset.step;renderGoalHud();check(nodes.goalDetail.hidden,'individual guidance collapses');s.runThoughts=50;renderGoalHud();check(!nodes.goalDetail.hidden&&nodes.goalDetail.textContent.includes('100'),'next step shown at 50');s.runThoughts=100;renderGoalHud();check(nodes.goalDetail.textContent.includes('500')&&nodes.goalDetail.textContent.includes('1000'),'sprout goal');s.runThoughts=1000;renderGoalHud();check(nodes.goalTitle.textContent==='选择生命载体'&&nodes.guideOpenModule.dataset.tab==='explore','carrier goal leads to the correct module');s.guideHints=false;renderGoalHud();check(nodes.guideOpenModule.hidden&&nodes.goalDetail.hidden&&!nodes.goalHud.hidden,'progress stays visible with hints off');s.guideHints=true;s.species='human';s.worldview='magic';s.mode='world';renderGoalHud();check(nodes.goalDetail.textContent.includes('信息收集'),'trial available goal');s.trialPlan.started=true;s.trialPlan.deadline=Date.now()+60000;renderGoalHud();check(nodes.goalDetail.textContent.includes('方案方向'),'choose direction goal');s.trialPlan.direction='protect';renderGoalHud();check(nodes.goalDetail.textContent.includes('200'),'draft cost goal');draftTrialPlan();s.thoughts=200;draftTrialPlan();let trial=draw('trial');check(trial.includes('已落实 0 / 3 项')&&trial.includes('还差 60 魔力')&&trial.includes('防护 · 浮动的边缘'),'actual plan steps, direction and shortfall');
s=fresh();s.mode='world';s.species='human';s.worldview='magic';s.thoughts=499;s.raceResources.mana=499;
check(draw('trial').includes('开始信息收集 · 免费'),'free detection shown');
startDetection();trial=draw('trial');
check(trial.includes('归纳整理')&&trial.includes('防护预案')&&trial.includes('资源储备')&&trial.includes('准备 · 500 念头 + 500 魔力')&&trial.includes('还差 1 念头 + 1 魔力'),'joint shortage and exact prices shown');
s.society.knowledge=1;check(draw('trial').includes('观测 · 1 知识'),'paid observation uses knowledge');
s.thoughts=2000;s.raceResources.mana=2000;chooseTrialDirection('protect');draftTrialPlan();prepareCrisis('protect');implementTrialPlan(0,1);
trial=draw('trial');check(!trial.includes('已投入 600 念头 + 600 魔力')&&trial.includes('已落实 · 12 魔力')&&trial.includes('仅用于保全结算'),'hide completed preparation and retain plan progress');
for(const sp of ['human','animal','plant']){
 s=fresh();s.mode='world';s.species=sp;s.worldview='magic';s.thoughts=1000;s.raceResources.mana=200;
 const route=firstCarrierRoutes[sp];trial=draw('trial');
 check(trial.includes(route.name)&&trial.includes('1700 念头 + 302 魔力')&&trial.includes('还差 700 念头 + 102 魔力')&&trial.includes('查看发展探索'),'pre-countdown checklist names route, entry and exact shortfalls');
 check(draw('explore').includes(route.name)&&draw('explore').includes('准备 · '+route.cost.carrier+' 魔力'),'carrier preparation has a real purchase card');
 s.raceResources.mana=302;learnFirstCarrierRoute();s.totalNodes=1;renderGoalHud();
 check(!draw('explore').includes('准备 · '+route.cost.carrier+' 魔力'),'completed carrier preparation hidden');check(draw('trial').includes('已具备 · '+route.name)&&draw('trial').includes('200 念头 + '+(302-route.cost.carrier)+' 魔力'),'pre-countdown shows only remaining costs');
 startDetection();chooseTrialDirection('protect');draftTrialPlan();trial=draw('trial');
 check(trial.includes('使用应变工具 · 免费')===(sp==='human')&&trial.includes('循迹辨险：你已辨出')===(sp==='animal'),'only the right carrier sees its action or direction hint');
 implementTrialPlan(0,1);implementTrialPlan(0,2);renderGoalHud();
 check(nodes.goalDetail.textContent.includes('基础幸存准备已齐')===(sp==='plant'),'rooted carrier gains readiness before full completion');
}
s=fresh();s.mode='growth';let text=draw('thought');check(!text.includes('思绪流动')&&!text.includes('思念拓展')&&!text.includes('知识汇聚'),'early upgrades hidden');
text=resources();check(text.includes('data-res="thought"')&&!text.includes('data-res="mind"')&&!text.includes('data-res="networkLinks"')&&!text.includes('data-res="networkCount"')&&!text.includes('data-res="ideology"'),'only available thought resources');
s.resourceSettingsOpen=true;check(!resources().includes('data-resource-visible="mind"'),'settings cannot expose locked resources');
s.runThoughts=50;text=draw('thought');check(text.includes('灵感')&&text.includes('Lv.0 / 15')&&text.includes('点击 1 → 6')&&text.includes('升级 · 200 念头'),'click upgrade metadata without affordability');check(!text.includes('思绪流动')&&!text.includes('思想萌发'),'later output hidden');
s.runThoughts=100;text=draw('thought');check(text.includes('思绪流动')&&text.includes('思想萌发'),'both unlock at 100');
s.runThoughts=500;s.thoughts=1000;text=draw('thought');check(text.includes('基础提升 · 资源产出')&&text.includes('进阶拓展 · 转化与能力'),'mind categories');check(text.includes('间隔 3000 → 2700 毫秒')&&text.includes('升级 · 150 念头')&&text.includes('需要：1000 念头、0 节点、0 链接'),'output and evolution costs');check(!text.includes('知识汇聚')&&!text.includes('思念拓展'),'evolution prerequisites respected');
buyUpgrade('frequency');text=draw('thought');check(text.includes('Lv.1 / 10')&&text.includes('升级 · 200 念头')&&text.includes('间隔 2700 → 2633 毫秒'),'metadata changes after actual purchase');
s.thoughts=1000;unlockMindEvolution('sprout');text=draw('thought');check(text.includes('基础提升 · 容量存储')&&text.includes('思念拓展')&&text.includes('10000 → 15000')&&!text.includes('知识汇聚'),'storage revealed by sprout');
text=resources();check(text.includes('data-res="mind"')&&!text.includes('data-res="networkLinks"'),'node resource appears after sprout');
s.totalNodes=10;s.mind=10;text=draw('thought');check(text.includes('知识汇聚')&&text.includes('需要：2000 念头、5 节点、0 链接'),'unaffordable evolution stays visible');check(text.includes('思绪凝聚'),'node capacity revealed');s.mind=0;check(draw('thought').includes('思绪凝聚'),'revealed capacity survives spending');
s.thoughts=2000;s.mind=5;unlockMindEvolution('knowledge');text=resources();check(text.includes('data-res="networkLinks"')&&!text.includes('data-res="networkCount"'),'link unlock distinct from network');
for(const sp of ['human','animal','plant'])for(const w of ['magic','cultivation','technology']){
 s=fresh();s.mode='world';s.species=sp;s.worldview=w;s.raceResources={[worlds[w].currency]:0};text=draw('species');check(text.includes('基础提升')&&text.includes('进阶拓展'),'carrier categories');check(text.includes('Lv.0 / 10')&&text.includes('总值 0 → 1')&&text.includes('升级 · '),'carrier metadata');const defs=raceEvolutionDefs[sp];check(text.includes(defs[0].name)&&!text.includes('<strong>'+defs[1].name+'</strong>'),'only available carrier abilities');
 text=resources();check(text.includes('data-res="'+worlds[w].currency+'"'),'base carrier currency visible');for(const [id] of worlds[w].resources.slice(1))check(!text.includes('data-res="'+id+'"'),'locked carrier currency hidden: '+id);
 s.raceEvolutions[defs[0].id]=true;text=draw('species');check(text.includes(defs[1].name)&&!text.includes('<strong>'+defs[0].name+'</strong>'),'hide completed ability and reveal next');s.raceEvolutions[defs[1].id]=true;text=draw('species');check(!text.includes('<strong>'+defs[1].name+'</strong>'),'hide completed later ability');
}
s=fresh();s.mode='world';s.species='human';s.worldview='magic';const stat=speciesUpgradeDefs().find(x=>x.kind==='stat');s.upgradeCaps[stat.id]=10;s.raceUpgrades[stat.id]=10;text=draw('species');check(text.includes('<strong>'+stat.name+'</strong>'),'temporary cap remains visible for expansion');s.upgradeCaps[stat.id]=1000;s.raceUpgrades[stat.id]=1000;text=draw('species');check(!text.includes('<strong>'+stat.name+'</strong>'),'permanently maxed upgrade hidden');
s=fresh();s.mode='summary';s.echo=0;text=draw('legacy');check(text.includes('永久念头容量加成 0 → 5000')&&text.includes('升级 · 1 回响')&&text.includes('Lv.0 / 持续扩展'),'legacy metadata');check(!text.includes('<strong>思维迅捷</strong>'),'locked legacy hidden');

// Completed records should work without a previously rendered upgrade card.
function archive(title){return completedCycleUpgrades().find(group=>group.title===title).entries}
s=fresh();panelEncyclopedia.clear();
check(completedCycleUpgrades().every(group=>group.entries.length===0),'new save has no completed records');
s.mode='world';s.species='human';s.worldview='magic';s.runThoughts=1000;
s.rateLv=10;s.mindEvolutions.sprout=true;
check(!archive('思维').some(entry=>entry.id==='frequency')&&archive('思维').some(entry=>entry.id==='v16-sprout'),'temporary cap excluded and stage unlock archived');
check(draw('thought').includes('思维·升级上限强化 · 思绪流动'),'temporary cap expansion still available');
s.rateLv=1000;s.upgradeCaps.frequency=1000;s.storage.mind=20;s.capacityLevels.node=20;
text=draw('thought');
check(!text.includes('思绪流动')&&!text.includes('思念拓展')&&!text.includes('思绪凝聚'),'finished mind upgrades no longer listed for purchase');
check(archive('思维').filter(entry=>entry.status.startsWith('已满级')).length===3,'mind production and capacity recorded at final cap');
s.raceEvolutions.horizon=true;s.raceEvolutions['magic-attune']=true;
s.raceUpgrades[stat.id]=1000;s.upgradeCaps[stat.id]=1000;s.traitChoices[stat.id+':10']='value';
s.lifeSprout=true;s.raceStageChoices[1]='growth';s.worldviewBranch='chaos';
s.trialPlan.started=true;s.crisisPrep.push('protect');s.crisisPrepPaid={protect:{thought:500,carrier:500}};
s.archiveLv=10;s.stageUnlocks.branch=true;s.civilization=1;
check(archive('载体').map(entry=>entry.id).includes('v16-trait-'+stat.id+'-10')&&archive('载体').some(entry=>entry.id===stat.id&&entry.status.startsWith('已满级')),'carrier trait and maxed stat archived together');
check(archive('发展探索').some(entry=>entry.id==='world-ability-magic-attune')&&archive('发展探索').some(entry=>entry.id==='race-stage-growth-1'&&entry.summary.includes('3%')),'world ability and chosen stage archived');
check(archive('灾变应对').some(entry=>entry.id==='v16-prep-protect'&&entry.details.some(line=>line.includes('500 念头 + 500 魔力'))),'paid trial preparation archived');
check(archive('文明与异界').some(entry=>entry.id==='establish-civilization'),'civilization stage archived');
check(archive('轮回遗产').some(entry=>entry.id==='archive'&&entry.status==='已满级 · Lv.10')&&archive('轮回遗产').some(entry=>entry.id==='branch'),'permanent stage and capped legacy archived outside settlement');

for(const id of ['mindCompleted','lifeCompleted','civilCompleted','legacyCompleted','encyclopediaEntries','encyclopediaArticle'])
  $(id).replaceChildren=function(){this.children=[]};
document.body={style:{}};
nodes.encyclopediaSearch={value:'',focus(){}};
nodes.cycleDialog={open:true,close(){this.open=false;nodes.cycleDataContent.scrollTop=0},showModal(){this.open=true}};
nodes.cycleDataContent={scrollTop:55};
renderCompletedCycleUpgrades();
const archivedButton=nodes.mindCompleted.children[0].children[1].children[0].children[0];
archivedButton.focus=()=>{document.activeElement=archivedButton};
archivedButton.onclick();
check(!nodes.cycleDialog.open&&!nodes.encyclopedia.hidden&&content(nodes.encyclopediaArticle).includes('首次升级缩短 10%'),'archived name opens its encyclopedia article');
closeEncyclopedia();
check(nodes.cycleDialog.open&&nodes.encyclopedia.hidden&&nodes.cycleDataContent.scrollTop===55&&document.activeElement===archivedButton,'encyclopedia returns to archive position');

// Use the purchase and challenge handlers that the game buttons invoke.
s = fresh();
s.mode = 'species';
s.runThoughts = 3000;
s.stageUnlocks.worldChoice = s.stageUnlocks.branch = true;
chooseSpecies('plant', 'magic');
selectWorldBranch('chaos');
s.thoughts = s.raceResources.mana = 1000000;
const carrierStat = raceStatDefs()[0];
for (let i = 0; i < 10; i++) buyUpgrade(carrierStat.id);
const paidUpgradeCount = s.log.length;
buyUpgrade(carrierStat.id);
check(s.log.length === paidUpgradeCount, 'blocked purchase leaves no memory entry');
chooseTrait(carrierStat.id, 10);
unlockRaceEvolution('photosynthesis');
buyStorage('race');
unlockMindEvolution('sprout');
buyStorage('mind');
s.mind = 9;
buyCapacity('node');
s.upgradeCaps.frequency = 1000;
for (let i = 0; i < 65; i++) buyUpgrade('frequency');
const memoryIncludes = text => s.log.some(entry => entry.text.includes(text));
check(memoryIncludes(`${carrierStat.name}提升至 Lv.1，`) && memoryIncludes(`${carrierStat.name}提升至 Lv.10，`), 'first and later carrier upgrades are recorded');
check(memoryIncludes('阶段特性') && memoryIncludes('选择世界观专精') && memoryIncludes('自动解锁魔力共鸣'), 'trait, branch selection and automatic ability are recorded');
check(memoryIncludes('载体仓库 · 承载强化提升至 Lv.1') && memoryIncludes('思念拓展提升至 Lv.1') && memoryIncludes('思绪凝聚提升至 Lv.1'), 'all types of storage purchases are recorded');
resolveStoryEvent(storyEventOptions()[0].id);
check(memoryIncludes(storyScenes.plant.title), 'story choice is recorded');
startDetection();
chooseTrialDirection('protect');
selectTrialKeep('knowledge');
s.trialPlan.deadline = Date.now() - 1;
check(resolveTimedTrial() && !resolveTimedTrial(), 'expired challenge resolves exactly once');
const phases = s.log.filter(entry => /^灾难(准备|发生|结束) ·/.test(entry.text));
check(phases.map(entry => entry.text.slice(0, 4)).join(',') === '灾难结束,灾难发生,灾难准备', 'disaster phases are recorded once in actual order');
check(memoryIncludes('保全优先项：保存知识'), 'explicit preservation choice is recorded');
s.echo += 10;
buyStageChoice('resourceFlow');
check(memoryIncludes('回响恒铸 · 资源涌流提升至 Lv.1'), 'legacy purchase is recorded');
drawMemory();
const visibleMemory = content($('storyLog'));
check(visibleMemory.includes('思绪流动提升至 Lv.65。') && visibleMemory.includes(`${carrierStat.name}提升至 Lv.1，`) && visibleMemory.includes('意识选择了植物'), 'sidebar displays the first records after more than 60 actions');

delete s.memoryLogVersion;
s.log = s.log.slice(0, 12);
restoreSavedMemoryProgress();
check(memoryIncludes('旧存档进度 · 载体与发展探索') && memoryIncludes(`${carrierStat.name} Lv.10`) && memoryIncludes(`${carrierStat.name} 10 阶段选择数值提升`), 'old saves surface remaining level and trait data as a snapshot');
const migratedLength = s.log.length;
s = JSON.parse(JSON.stringify(s));
restoreSavedMemoryProgress();
check(s.log.length === migratedLength, 'saved snapshot is not duplicated on reload');
for (let i = 1; i <= 300; i++) logEvent(`操作 ${i}`);
s.cycle++;
logEvent('操作 301');
drawMemory();
const memories = $('storyLog').children.filter(row => row.className === 'story-log-entry');
check(memories.length === 300 && s.log.length === 300, 'recent operation list and save are both capped at 300');
check(memories[0].children[1].textContent === '操作 301' && memories.at(-1).children[1].textContent === '操作 2', 'newest operation is first and the oldest operation is evicted across cycles');
const memoryArchive = $('storyLog').children.at(-1);
check(memoryArchive.className === 'story-log-archive' && !memoryArchive.open && content(memoryArchive).includes('查看经历与准备'), 'recaps remain available separately from the operation list');

const offlineBody = $('offlineBody');
offlineBody.replaceChildren = function() { this.children = []; };
function offlineLines(report) {
  showOfflineReport(report);
  return offlineBody.children.map(line => line.textContent);
}
s = fresh();
s.mode = 'world';
s.species = 'human';
s.worldview = 'magic';
s.mindEvolutions.sprout = true;
s.disturbances = 1000;
s.thoughts = thoughtCapacity();
s.mind = nodeCapacity();
s.raceResources.mana = raceCapacity('mana');
s.savedAt = 1000;
const fullReport = settleOffline(s.savedAt + (OFFLINE_LIMIT + 1) * 1000);
let lines = offlineLines(fullReport);
check(fullReport.blockedResources.length === 4 && fullReport.fullResources.length === 4, 'fixture reaches both offline capacity conditions');
check(lines.length === 2 && lines[0] === '思维与载体资源达到库存上限，继续挂机无法获得更多资源。' && lines[1] === '建议：提高库存上限，进行升级。', 'full report shows only one warning and the suggestion');
check($('offlineTime').textContent.includes('本次结算：8 小时'), 'settlement duration stays in the header');

s.raceResources.mana -= 10;
lines = offlineLines(settleOffline(s.savedAt + 5000));
check(lines[0] === '获得：' && lines[1] === '载体：5 魔力。' && lines.every(line => !line.startsWith('思维：')), 'carrier-only gains omit the mind group');
check(lines.filter(line => line.includes('达到库存上限')).length === 1 && lines.some(line => line.includes('产出受限')), 'partially full resources get one warning');

const smallReport = {elapsed: 5, used: 5, thoughts: 2, disturbances: 0, nodes: 0, resources: [{name: '魔力', amount: 0}]};
check(offlineLines(smallReport).join('|') === '获得：|思维：2 念头。', 'only positive resources are listed');
check(offlineLines({...smallReport, thoughts: 0, nodes: 1, nodeSpent: 500}).join('|') === '获得：|思维：1 知识节点（合成消耗 500 念头）。', 'node synthesis reports actual gains and their cost');
check(offlineLines({...smallReport, blockedResources: ['念头']}).filter(line => line.includes('达到库存上限')).length === 1, 'temporary capacity restrictions still report once');
print('upgrade visibility, carrier combinations, cycle memory and offline report OK');return;
'''
source = source.replace("// UI_EVENTS_BEGIN", test + "// UI_EVENTS_BEGIN", 1)
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'upgrade_visibility.js'
    path.write_text(prefix + source)
    subprocess.run([shutil.which('jsc') or '/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc', str(path)], check=True)
