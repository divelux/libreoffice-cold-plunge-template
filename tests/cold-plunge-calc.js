'use strict';
// cold-plunge-calc — same formulas as the free web calculators at https://diveluxwellness.com/tools/ (DIVELUX Wellness).
// For general education only, not medical advice.
const RATES = require('./rates.json');
const GAL_L = 3.785411784, LB_KG = 0.45359237, IN3_PER_GAL = 231, LB_PER_GAL = 8.345;
const C_WATER = 4.18, C_ICE = 2.05, L_FUSION = 333.55, KJ_PER_BTU = 1.05506;
const fToC = f => (f - 32) * 5 / 9;
const cToF = c => c * 9 / 5 + 32;
function units(u) { if (u !== 'us' && u !== 'metric') throw new RangeError("units must be 'us' or 'metric'"); return u === 'us'; }

/** Ice to cool `volume` from `start` to `target`. us: gallons, °F, lb; metric: liters, °C, kg. */
function iceNeeded(volume, start, target, opts = {}) {
  const us = units(opts.units || 'us');
  const loss = opts.loss == null ? 0.20 : opts.loss;
  if (!(volume > 0)) throw new RangeError('volume must be positive');
  const t1 = us ? fToC(start) : start, t2 = us ? fToC(target) : target;
  let ti = opts.iceTemp == null ? fToC(25) : (us ? fToC(opts.iceTemp) : opts.iceTemp);
  if (!(t2 < t1)) throw new RangeError('target must be colder than the starting water');
  ti = Math.min(ti, 0);
  const kgWater = us ? volume * GAL_L : volume;
  const heatKJ = kgWater * C_WATER * (t1 - t2) * (1 + Math.max(0, loss));
  const iceKg = heatKJ / (C_ICE * (0 - ti) + L_FUSION + C_WATER * Math.max(t2, 0));
  const ice = us ? iceKg / LB_KG : iceKg;
  const out = { ice, iceUnit: us ? 'lb' : 'kg', heatKJ, heatBTU: heatKJ / KJ_PER_BTU,
    waterRise: us ? iceKg / GAL_L : iceKg, waterRiseUnit: us ? 'gal' : 'L', belowIceLimit: t2 <= 0.5, bags: null, cost: null };
  if (opts.bag > 0) {
    out.bags = Math.ceil(ice / opts.bag);
    if (opts.pricePerBag >= 0) out.cost = Math.round(out.bags * opts.pricePerBag * 100) / 100;
  }
  return out;
}

/** Tub volume, fill line, water weight and floor load. shape: round | rect | oval. us: inches/lb/gal; metric: cm/kg/L. */
function tubVolume(shape, height, waterDepth, opts = {}) {
  const us = units(opts.units || 'us'), bw = opts.bodyWeight || 0;
  const area = shape === 'round' ? Math.PI * (opts.diameter || 0) ** 2 / 4
    : shape === 'rect' ? (opts.length || 0) * (opts.width || 0)
    : shape === 'oval' ? Math.PI * (opts.length || 0) * (opts.width || 0) / 4 : NaN;
  if (Number.isNaN(area)) throw new RangeError("shape must be 'round', 'rect' or 'oval'");
  if (!(area > 0 && height > 0 && waterDepth > 0)) throw new RangeError('dimensions must be positive');
  const vol = x => us ? x / IN3_PER_GAL : x / 1000;
  const brim = vol(area * height), full = vol(area * waterDepth);
  const displaced = us ? 0.9 * bw / LB_PER_GAL : 0.9 * bw, fill = full - displaced;
  if (fill <= 0) throw new RangeError('water depth is too low for this body weight');
  const weight = us ? fill * LB_PER_GAL : fill, footprint = us ? area / 144 : area / 10000;
  return { brim, fill, fillDepth: fill * (us ? IN3_PER_GAL : 1000) / area, displaced, waterWeight: weight,
    floorLoad: (weight + bw) / footprint, overflow: waterDepth > height,
    volumeUnit: us ? 'gal' : 'L', lengthUnit: us ? 'in' : 'cm', weightUnit: us ? 'lb' : 'kg', loadUnit: us ? 'lb/ft2' : 'kg/m2' };
}

/** Chiller electricity cost: watts × hours ÷ 1000 × days × ¢/kWh ÷ 100. */
function chillerCost(watts, hoursPerDay, opts = {}) {
  if (!(watts > 0) || !(hoursPerDay >= 0 && hoursPerDay <= 24)) throw new RangeError('watts must be positive and hours between 0 and 24');
  let c = opts.centsPerKwh;
  if (c == null) {
    c = opts.state == null ? RATES.us_average : RATES.states[opts.state];
    if (c == null) throw new RangeError('unknown state: ' + opts.state);
  }
  const days = opts.daysPerMonth || 30.4, kwhDay = watts * hoursPerDay / 1000;
  return { kwhDay, kwhMonth: kwhDay * days, costMonth: kwhDay * days * c / 100, costYear: kwhDay * 365 * c / 100, centsPerKwh: c };
}

module.exports = { iceNeeded, tubVolume, chillerCost, stateRates: () => JSON.parse(JSON.stringify(RATES)), fToC, cToF };
