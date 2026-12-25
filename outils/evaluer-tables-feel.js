/*
 * Fait évaluer par l'interpréteur FEEL feelin (bpmn.io) les cellules des
 * tables de décision exécutables exportées par outils/exporter-tables.py.
 *
 * Pour chaque règle, une entrée témoin qui satisfait ses cellules est
 * construite, puis toutes les règles de la table sont évaluées sur cette
 * entrée. Sous la politique UNIQUE, la règle témoin doit être la seule
 * applicable ; sous la politique FIRST, elle doit être la première.
 *
 *     npm install feelin
 *     node outils/evaluer-tables-feel.js tables.json
 */
const fs = require('fs');
const { unaryTest } = require('feelin');

const tables = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).filter(t => t.executable);

function vide(cellule) {
  return cellule === undefined || cellule.trim() === '-';
}

function temoin(cellule, type) {
  if (vide(cellule)) return type === 'number' ? 0 : type === 'boolean' ? false : '';
  const c = cellule.trim();
  if (c === 'true') return true;
  if (c === 'false') return false;
  let m = c.match(/^(<=|>=|<|>)\s*(-?\d+(?:\.\d+)?)$/);
  if (m) {
    const v = Number(m[2]);
    return m[1] === '<' ? v - 1 : m[1] === '>' ? v + 1 : v;
  }
  if (/^-?\d+(?:\.\d+)?$/.test(c)) return Number(c);
  m = c.match(/^"([^"]*)"$/);
  if (m) return m[1];
  m = c.match(/^[\[(\]]\s*(-?\d+(?:\.\d+)?)\s*\.\.\s*(-?\d+(?:\.\d+)?)\s*[\])\[]$/);
  if (m) return (Number(m[1]) + Number(m[2])) / 2;
  if (/^not\(/.test(c)) return 'autre valeur';
  return undefined;
}

function applicable(regle, entrees, valeurs) {
  for (const e of entrees) {
    const cellule = regle.cellules[e.variable];
    if (vide(cellule)) continue;
    const resultat = unaryTest(cellule, { '?': valeurs[e.variable] });
    if (resultat.warnings && resultat.warnings.length) {
      throw new Error('cellule refusée par l\'interpréteur : ' + cellule);
    }
    if (resultat.value !== true) return false;
  }
  return true;
}

let nbRegles = 0;
let nbCellules = 0;
const ecarts = [];
const parEnsemble = {};

for (const t of tables) {
  const bilan = parEnsemble[t.ensemble] = parEnsemble[t.ensemble] || { tables: 0, regles: 0 };
  bilan.tables += 1;
  bilan.regles += t.regles.length;
  t.regles.forEach((regle, k) => {
    nbRegles += 1;
    const valeurs = {};
    for (const e of t.entrees) {
      const v = temoin(regle.cellules[e.variable], e.type);
      if (v === undefined) {
        ecarts.push([t.modele, t.decision, 'règle ' + (k + 1), 'entrée témoin non construite']);
        return;
      }
      valeurs[e.variable] = v;
      if (!vide(regle.cellules[e.variable])) nbCellules += 1;
    }
    let applicables;
    try {
      applicables = t.regles.map((r, i) => (applicable(r, t.entrees, valeurs) ? i : -1))
        .filter(i => i >= 0);
    } catch (erreur) {
      ecarts.push([t.modele, t.decision, 'règle ' + (k + 1), erreur.message]);
      return;
    }
    const juste = t.politique === 'UNIQUE'
      ? applicables.length === 1 && applicables[0] === k
      : applicables.length >= 1 && applicables[0] === k;
    if (!juste) {
      ecarts.push([t.modele, t.decision, 'règle ' + (k + 1),
        t.politique + ', règles applicables : ' + applicables.map(i => i + 1).join(', ')]);
    }
  });
}

for (const [ensemble, bilan] of Object.entries(parEnsemble)) {
  console.log(ensemble + ' ; ' + bilan.tables + ' tables exécutables ; ' + bilan.regles + ' règles');
}
console.log('total ; ' + tables.length + ' tables exécutables ; ' + nbRegles + ' règles ; '
  + nbCellules + ' cellules évaluées ; ' + ecarts.length + ' écart(s)');
for (const e of ecarts) console.log('  ' + e.join(' ; '));
process.exit(ecarts.length ? 1 : 0);
