'use strict';

const International = (() => {
  const statuses = {
    blocked: 'Заблокирован', research: 'Только исследование', verified: 'Канал подтверждён'
  };
  const demo = base => ({
    ...base, received_by_currency: [{currency:'USD', minor:12500, confirmed:true}],
    markets: [
      {name:'Демо RFP',status:'verified',reason:'Синтетический пример допуска'},
      {name:'Демо площадка',status:'research',reason:'Допуск и выплаты требуют проверки'}
    ],
    orders: [...base.orders,
      {id:'demo-us-rfp',title:'Демо RFP · аудит интеграции',permitted:true,channel:'Демо RFP',channel_verified:true,
        stage:'ready',stage_minor:125000,cost_minor:35000,hours:6,payment_due:'2026-12-28',expires:'2026-12-29',
        scope:1,approved_scope:1,sent:false,sent_evidence:false,
        international:{currency:'USD',budget_minor:180000,country:'US',eligibility:'verified',payout:'verified',
          fx:{rub_per_unit:'80.25',date:'2026-12-25',basis:'Синтетический курс для демонстрации',demo:true}}},
      {id:'demo-jp-rfp',title:'Демо RFP · сверка таблиц',permitted:true,channel:'Демо площадка',channel_verified:false,
        stage:'ready',stage_minor:160000,cost_minor:null,hours:8,payment_due:null,expires:'2026-12-29',
        scope:1,approved_scope:1,sent:false,sent_evidence:false,
        international:{currency:'JPY',budget_minor:230000,country:'JP',eligibility:'unknown',payout:'unknown',fx:null}}
    ]
  });

  function validateOrder(order, snapshot) {
    const ext = order.international;
    check(ext && optional(ext.country) && ['verified','unknown','blocked'].includes(ext.eligibility) &&
      ['verified','unknown','blocked'].includes(ext.payout) &&
      numberOrNull(ext.budget_minor) && !(ext.budget_minor < 0), 'международный заказ');
    Money.scale(ext.currency);
    if (ext.fx != null) {
      const rate = ext.fx;
      check(date(rate.date) && rate.date <= snapshot.as_of.slice(0,10) && string(rate.basis) &&
        rate.demo === (snapshot.mode === 'demo'), 'основание курса');
      for (const amount of [0,ext.budget_minor,order.stage_minor]) {
        if (amount != null) Money.rubEquivalent(amount,ext.currency,rate.rub_per_unit);
      }
    }
  }
  function validateSnapshot(s) {
    if (s.markets !== undefined) {
      check(Array.isArray(s.markets) && s.markets.length <= 100 && s.markets.every(m =>
        m && string(m.name) && string(m.reason) && Object.hasOwn(statuses,m.status)), 'рынки');
    }
    if (s.received_by_currency !== undefined) {
      check(Array.isArray(s.received_by_currency) && s.received_by_currency.length <= 100, 'поступления по валютам');
      const seen = new Set();
      for (const row of s.received_by_currency) {
        check(row && row.confirmed === true && integer(row.minor) && row.minor >= 0 &&
          row.currency !== 'RUB' && !seen.has(row.currency), 'подтверждённая валютная сумма');
        Money.scale(row.currency);
        seen.add(row.currency);
      }
    }
  }
  function renderOrder(parent,o,reason) {
    const x = o.international;
    const show = value => value == null ? '—' : Money.format(value,x.currency) + (x.currency === 'RUB' ? ' RUB' : '');
    const converted = value => x.fx && value != null
      ? ' (≈ ' + money(Money.rubEquivalent(value,x.currency,x.fx.rub_per_unit)) + ')' : '';
    const scopeMismatch = ['approved','ready'].includes(o.stage) && !validScope(o);
    const status = reason || (scopeMismatch ? 'Новая оценка и согласование ТЗ' :
      o.stage === 'ready' ? 'Готовность подтверждена в снимке' : 'Канал и допуск подтверждены');
    const rate = x.fx ? (x.fx.demo ? 'Демо-курс' : 'Курс') + ' · ' +
      x.fx.rub_per_unit + ' RUB / ' + x.currency + ' · ' + x.fx.date + ' · ' + x.fx.basis : 'Эквивалент: курс неизвестен';
    const detail = [x.country ?? 'Страна неизвестна',o.channel ?? 'Канал неизвестен',
      'Бюджет ' + show(x.budget_minor) + converted(x.budget_minor),
      'Этап ' + show(o.stage_minor) + converted(o.stage_minor),
      rate, o.payment_due ? 'Оплата — ориентир ' + o.payment_due : 'Срок оплаты неизвестен'].join(' · ');
    item(parent,o.title,detail,status,Boolean(reason || scopeMismatch));
  }
  function render(s,day) {
    const section = $('international');
    section.replaceChildren();
    const received = s?.received_by_currency;
    section.append(make('h3',s?.mode === 'demo' ? 'Демо-поступления по валютам' : 'Подтверждённые поступления по валютам'));
    if (!received?.length) empty(section,'Подтверждённых валютных сумм в снимке нет.');
    else for (const amount of received) {
      item(section,Money.format(amount.minor,amount.currency),'В исходной валюте');
    }
    const orders = (s?.orders ?? []).filter(o=>o.international !== undefined);
    const active = new Set();
    if (orders.length) {
      const groups = [...new Set(orders.map(o=>o.international.currency))].sort();
      const names = new Map((s.markets ?? []).map(m=>[m.name,m.status]));
      section.append(make('h3','Допущенные заказы по валютам'));
      for (const currency of groups) {
        const all = orders.filter(o=>o.international.currency===currency);
        // Check uniqueness across currencies and domestic entries before ranking.
        const eligible = all.filter(o => s.orders.filter(p=>p.id.toLowerCase()===o.id.toLowerCase()).length===1 &&
          o.channel && o.channel_verified && (!names.has(o.channel) || names.get(o.channel)==='verified') &&
          o.international.eligibility==='verified' && o.international.payout==='verified');
        for (const order of queue(eligible,day)) {
          active.add(order);
          renderOrder(section,order);
        }
      }
      if (!active.size) empty(section,'Допущенных актуальных международных заказов в очереди нет.');
      const held = orders.filter(o=>!active.has(o));
      if (held.length) {
        section.append(make('h3','Исследование и блокеры'));
        for (const order of held) {
          const ext = order.international;
          const channel = names.get(order.channel);
          const missing = [
            !order.channel_verified || !order.channel || (channel && channel!=='verified') ? 'канал: ' + (statuses[channel] ?? 'не подтверждён') : null,
            ext.eligibility!=='verified' ? 'допуск: ' + (ext.eligibility==='blocked' ? 'ограничен' : 'не подтверждён') : null,
            ext.payout!=='verified' ? 'выплата: ' + (ext.payout==='blocked' ? 'заблокирована' : 'не подтверждена') : null
          ].filter(Boolean);
          renderOrder(section,order,'Вне активной очереди · ' +
            (missing.length ? missing.join(' · ') : 'проверьте срок, стадию, разрешение и уникальность'));
        }
      }
    } else empty(section,'Международных карточек в этом снимке нет.');
    if (s?.markets?.length) {
      section.append(make('h3','Статусы каналов'));
      const grid = make('div',null,'market-grid');
      for (const market of s.markets) item(grid,market.name,market.reason,statuses[market.status],market.status!=='verified');
      section.append(grid);
    }
  }
  return {validateOrder,validateSnapshot,render,demo};
})();
