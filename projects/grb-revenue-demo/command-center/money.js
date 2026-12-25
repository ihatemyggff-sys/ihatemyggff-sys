// Adapted from Junian Triajianto, src/lib/money.ts (MIT; see LICENSE.donor).
// RUB has two decimal places. Reject invalid data, preserve exact cent rounding.
const Money = (() => {
  function isValidAmount(n) {
    return typeof n === 'number' && Number.isFinite(n) && !Number.isNaN(n);
  }
  const currencies = new Set(Intl.supportedValuesOf('currency'));
  function scale(currency) {
    if (!currencies.has(currency)) throw new TypeError('Неизвестная ISO-валюта');
    return new Intl.NumberFormat('ru-RU', {style:'currency',currency}).resolvedOptions().maximumFractionDigits;
  }
  function toMinor(amount, currency = 'RUB') {
    if (!isValidAmount(amount)) throw new TypeError('Некорректная сумма');
    const [mantissa, exponent = '0'] = Math.abs(amount).toString().split('e');
    const [integer, fraction = ''] = mantissa.split('.');
    const digits = BigInt(integer + fraction);
    const shift = scale(currency) + Number(exponent) - fraction.length;
    const divisor = shift < 0 ? 10n ** BigInt(-shift) : 1n;
    const cents = shift < 0 ? (digits + divisor / 2n) / divisor : digits * 10n ** BigInt(shift);
    const minor = Number(cents) * Math.sign(amount);
    if (!Number.isSafeInteger(minor)) throw new RangeError('Сумма вне диапазона');
    return minor === 0 ? 0 : minor;
  }
  function fromMinor(minor, currency = 'RUB') {
    if (!Number.isSafeInteger(minor)) throw new TypeError('Ожидаются целые копейки');
    return minor / Math.pow(10, scale(currency));
  }
  function format(minor, currency = 'RUB') {
    fromMinor(minor, currency);
    const decimals = scale(currency);
    const base = 10n ** BigInt(decimals);
    const cents = BigInt(minor);
    const absolute = cents < 0n ? -cents : cents;
    const rubles = (absolute / base).toLocaleString('ru-RU');
    const fraction = absolute % base;
    return (cents < 0n ? '−' : '') + rubles +
      (fraction ? ',' + String(fraction).padStart(decimals, '0') : '') + '\u00a0' + (currency === 'RUB' ? '₽' : currency);
  }
  function rubEquivalent(minor, currency, rate) {
    if (!Number.isSafeInteger(minor) || minor < 0) throw new TypeError('Некорректная сумма');
    if (typeof rate !== 'string' || !/^\d{1,12}(?:\.\d{1,8})?$/.test(rate)) {
      throw new TypeError('Некорректный курс');
    }
    const [major, fraction = ''] = rate.split('.');
    const numerator = BigInt(major + fraction);
    if (numerator <= 0n) throw new RangeError('Курс должен быть положительным');
    const denominator = 10n ** BigInt(fraction.length + scale(currency));
    const cents = (BigInt(minor) * numerator * 100n + denominator / 2n) / denominator;
    if (cents > BigInt(Number.MAX_SAFE_INTEGER)) throw new RangeError('Эквивалент вне диапазона');
    return Number(cents);
  }
  return {toMinor, fromMinor, format, scale, rubEquivalent};
})();
