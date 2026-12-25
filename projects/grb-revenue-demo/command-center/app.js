'use strict';

const $ = id => document.getElementById(id);
const labels = ['Лид', 'Отклик отправлен', 'Ответ', 'ТЗ согласовано', 'В работе', 'Проверено / сдано', 'Оплата'];
const unknown = 'Неизвестно';
const DEMO = {
  schema: 'grb-revenue', version: 1, mode: 'demo', source: 'Синтетический пример',
  as_of: '2026-12-25T13:00:00Z', deadline: '2026-12-30', goal: 30000000,
  cash: 2200000, settled: 1700000, profit: 1250000, debt: 800000, unknown: 1,
  funnel: [5, 3, 2, 1, 1, 1, 1], slots: [null, null],
  actions: [{title:'Уточнить срок оплаты этапа', due:'2026-12-26', blocker:'Срок подтверждения зависит от заказчика'}],
  orders: [
    {id:'demo-integration', title:'Интеграция первого этапа', permitted:true, channel:'Direct Email', channel_verified:true, stage:'approved', stage_minor:3500000, cost_minor:1100000, hours:8, payment_due:'2026-12-27', expires:'2026-12-28', scope:2, approved_scope:2, sent:true, sent_evidence:true},
    {id:'demo-report', title:'Проверка выгрузки', permitted:true, channel:'Gmail', channel_verified:true, stage:'ready', stage_minor:2400000, cost_minor:800000, hours:4, payment_due:'2026-12-28', expires:'2026-12-29', scope:3, approved_scope:2, sent:true, sent_evidence:false},
    {id:'demo-unknown', title:'Разбор документации', permitted:true, channel:null, channel_verified:false, stage:'lead', stage_minor:null, cost_minor:null, hours:null, payment_due:null, expires:'2026-12-29', scope:null, approved_scope:null, sent:false, sent_evidence:false}
  ]
};

function make(tag, value, className) {
  const element = document.createElement(tag);
  if (value != null) element.textContent = value;
  if (className) element.className = className;
  return element;
}
function check(ok, field) {
  if (!ok) throw new Error('Некорректное поле: ' + field);
}
const integer = value => Number.isSafeInteger(value);
const numberOrNull = value => value === null || integer(value);
const string = value => typeof value === 'string' && value.length > 0 && value.length <= 180;
const optional = value => value === null || string(value);
const date = value => {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const parsed = new Date(value + 'T00:00:00Z');
  return Number.isFinite(+parsed) && parsed.toISOString().slice(0, 10) === value;
};
const ufaday = () => new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Yekaterinburg'}).format(new Date());

function validate(s) {
  check(s && s.schema === 'grb-revenue' && s.version === 1, 'schema/version');
  check(['actual','demo'].includes(s.mode), 'mode');
  check(s.mode !== 'actual' || s.source === 'Google Sheets · Сводка', 'source actual');
  check(string(s.source) && typeof s.as_of === 'string' &&
    /^\d{4}-\d{2}-\d{2}T.*(?:Z|[+-]\d{2}:\d{2})$/.test(s.as_of) &&
    date(s.as_of.slice(0,10)) && Number.isFinite(Date.parse(s.as_of)) &&
    Date.parse(s.as_of) <= Date.now()+300000 && date(s.deadline), 'даты/источник');
  for (const key of ['goal','cash','settled','profit','debt','unknown']) {
    check(numberOrNull(s[key]) && (key === 'profit' || s[key] === null || s[key] >= 0), key);
  }
  check(Array.isArray(s.funnel) && s.funnel.length === 7 &&
    s.funnel.every(n => numberOrNull(n) && (n === null || n >= 0)), 'funnel');
  check(Array.isArray(s.slots) && s.slots.length === 2 && s.slots.every(
    slot => slot === null || (['busy','blocked','free'].includes(slot.state) && string(slot.evidence))), 'slots');
  check(Array.isArray(s.actions) && s.actions.length <= 40 && s.actions.every(a =>
    a && string(a.title) && (a.due === null || date(a.due)) && optional(a.blocker ?? null)), 'actions');
  check(s.orders === null || (Array.isArray(s.orders) && s.orders.length <= 1000), 'orders');
  for (const order of s.orders ?? []) {
    check(order && typeof order.id === 'string' && /^[a-z0-9][a-z0-9_-]{0,80}$/i.test(order.id)
      && string(order.title) && optional(order.channel), 'order.id/title/channel');
    check(s.mode !== 'actual' || !order.id.toLowerCase().startsWith('demo-'), 'order.id demo');
    check(['lead','sent','response','approved','running','ready','delivered','paid'].includes(order.stage), 'stage');
    check(['permitted','channel_verified','sent','sent_evidence'].every(key => typeof order[key] === 'boolean'), 'order flags');
    check(['stage_minor','cost_minor','hours','scope','approved_scope'].every(key =>
      numberOrNull(order[key]) && (order[key] === null || order[key] >= 0)), 'order money/hours/scope');
    if (order.international !== undefined) International.validateOrder(order, s);
    check(order.hours !== 0 && ['payment_due','expires'].every(key => order[key] === null || date(order[key])), 'order dates');
  }
  International.validateSnapshot(s);
  return s;
}
const money = amount => amount == null ? '—' : Money.format(amount);
const count = amount => amount == null ? '—' : String(amount);
const validScope = order => order.scope !== null && order.scope === order.approved_scope;
function margin(order) {
  return [order.stage_minor, order.cost_minor, order.hours].includes(null)
    ? null : BigInt(order.stage_minor) - BigInt(order.cost_minor);
}
function compareMargin(a,b) {
  const first = margin(a), second = margin(b);
  if (first === null || second === null) return Number(first === null) - Number(second === null);
  const delta = second * BigInt(a.hours) - first * BigInt(b.hours);
  return delta > 0n ? 1 : delta < 0n ? -1 : 0;
}
function queue(orders, day) {
  const frequencies = new Map();
  for (const order of orders) {
    const id = order.id.toLowerCase();
    frequencies.set(id, (frequencies.get(id) ?? 0) + 1);
  }
  const eligible = orders.filter(order => frequencies.get(order.id.toLowerCase()) === 1 &&
    order.permitted && order.expires !== null && order.expires >= day &&
    !['running','delivered','paid'].includes(order.stage));
  return eligible.sort((a,b) =>
    Number(Boolean(b.channel && b.channel_verified)) - Number(Boolean(a.channel && a.channel_verified)) ||
    Number(b.stage_minor > 0) - Number(a.stage_minor > 0) ||
    (a.payment_due ?? '9999').localeCompare(b.payment_due ?? '9999') ||
    compareMargin(a,b) || a.id.localeCompare(b.id,'en'));
}
function item(section, title, detail, tag, alert = false) {
  const body = make('div', null, 'item');
  body.append(make('strong', title), make('p', detail, 'muted'));
  if (tag) body.append(make('p', tag, alert ? 'warning' : 'tag'));
  section.append(body);
}
function empty(section, message) {
  section.append(make('p', message, 'muted empty'));
}
let lastActual = null;
function render(s, error) {
  if (s?.mode === 'actual') lastActual = s;
  const reference = $('actual-reference');
  reference.hidden = s?.mode !== 'demo';
  reference.textContent = lastActual ?
    'Факт из последнего снимка Sheets · ' + lastActual.as_of +
    ' · поступления ' + money(lastActual.cash) + ' · чистая прибыль ' + money(lastActual.profit) :
    'Фактический снимок Sheets ещё не открыт.';
  const stale = s && Date.now()-Date.parse(s.as_of)>3600000;
  $('fresh').className = 'fresh' + (error || stale || s?.mode === 'demo' ? ' warning' : '');
  $('fresh').textContent = error || (s ? [
    s.mode === 'demo' ? 'ДЕМО · СИНТЕТИКА' : 'ФАКТЫ · ' + s.source,
    stale ? 'УСТАРЕЛО' : 'Снимок моложе часа',
    new Intl.DateTimeFormat('ru-RU',{dateStyle:'short',timeStyle:'short',timeZone:'Asia/Yekaterinburg'}).format(new Date(s.as_of)) + ' Уфа',
    'Цель до ' + s.deadline
  ].join(' · ') : 'НЕТ ДАННЫХ · Откройте проверенный JSON-снимок');
  for (const id of ['metrics','funnel','orders','slots','actions']) $(id).replaceChildren();
  const demo = s?.mode === 'demo';
  const financials = [
    ['Цель чистой прибыли',money(s?.goal ?? 30000000)],
    [demo ? 'Демо-поступления' : 'Получено денег',money(s?.cash)],
    ['Принято и оплачено',money(s?.settled)], ['Чистая прибыль',money(s?.profit)],
    ['Подтверждённый долг',money(s?.debt)], ['Сделки без суммы',count(s?.unknown)]
  ];
  financials.forEach(([label,value],i) => {
    const card = make('div',null,i<2?'metric primary':'metric');
    card.append(make('span',label,'muted'),make('strong',value));
    $('metrics').append(card);
  });
  labels.forEach((label,i) => {
    const stage = make('div',null,'stage');
    stage.append(make('strong',count(s?.funnel[i])),make('span',label,'muted'));
    $('funnel').append(stage);
  });
  const day = demo ? s.as_of.slice(0,10) : ufaday();
  if (!s?.orders) empty($('orders'),'Детали заказов отсутствуют в снимке.');
  else {
    const ordered = queue(s.orders.filter(o => o.international === undefined),day);
    if (!ordered.length) empty($('orders'),'Нет уникальных актуальных заказов с разрешённым обращением.');
    for (const o of ordered) {
      const mismatch = ['approved','ready'].includes(o.stage) && !validScope(o);
      const result = margin(o);
      const hourly = result === null ? 'маржа/ч неизвестна' :
        'маржа/ч ≈ ' + money(Number(result / BigInt(o.hours)));
      const expected = o.payment_due ? 'оценка оплаты ' + o.payment_due : 'срок оплаты неизвестен';
      const channel = o.channel && o.channel_verified ? o.channel : 'канал не подтверждён';
      const stage = mismatch ? 'Новая оценка и согласование ТЗ' :
        o.stage === 'ready' ? 'Готов к передаче' : o.sent && o.sent_evidence ? 'Отправка подтверждена' : 'Отправка не подтверждена';
      item($('orders'),o.title,[channel, money(o.stage_minor), expected,hourly,'до '+o.expires].join(' · '),stage,mismatch);
    }
  }
  [0,1].forEach(i => {
    const slot = stale && !demo ? null : s?.slots[i];
    item($('slots'),'Слот ' + (i+1),slot?.evidence ?? 'Нет проверенного сигнала загрузки',
        slot ? {busy:'Занят',blocked:'Блокер',free:'Свободен по подтверждению'}[slot.state] : unknown);
  });
  International.render(s, day);
  if (!s?.actions.length) empty($('actions'),'Нет проверенных действий в снимке.');
  else [...s.actions].sort((a,b)=>(a.due ?? '9999').localeCompare(b.due ?? '9999')).forEach(a =>
    item($('actions'),a.title,a.due ? 'Дедлайн '+a.due : 'Дедлайн неизвестен',a.blocker,Boolean(a.blocker)));
}

async function open(input) {
  const file = input.files[0];
  if (!file) return undefined;
  check(file.size <= 1000000, 'размер файла');
  return JSON.parse(await file.text());
}
$('file').addEventListener('change', async event => {
  try {
    const data = await open(event.target);
    if (data !== undefined) render(validate(data));
  } catch (error) {
    render(null,'СНИМОК ОТКЛОНЁН · ' + error.message);
  } finally { event.target.value = ''; }
});
$('pilot').addEventListener('change', async event => {
  try {
    const pilot = await open(event.target);
    if (pilot === undefined) return;
    check(pilot?.schema === 'grb-pilot-slots' && pilot.version === 1 &&
      Array.isArray(pilot.observed) && pilot.observed.length <= 2 &&
      pilot.observed.every(o => /^demo-[a-z0-9_-]+$/.test(o.id) &&
        ['running','testing','review'].includes(o.last_stage)), 'pilot');
    $('pilot-status').textContent = 'СИНТЕТИКА · ' + (pilot.observed.length
      ? pilot.observed.map(o => o.id + ' · последний этап ' + o.last_stage).join(' / ')
      : 'Оба активных слота неизвестны. Активных записей в журнале нет.');
  } catch (error) {
    $('pilot-status').textContent = 'Снимок пилота отклонён · ' + error.message;
  } finally { event.target.value = ''; }
});
$('demo').addEventListener('click',()=>render(validate(International.demo(DEMO))));
render(null);
