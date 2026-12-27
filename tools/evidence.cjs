// Standard-library CSV checks for the three energy studies. These tables
// are unquoted, comma-free fields with no embedded line breaks.
'use strict';
const fs = require('node:fs');
const path = require('node:path');

module.exports = function evidence(directory) {
    const args = process.argv.slice(2);
    const write = args.length === 1 && args[0] === '--write';
    function check(ok, label) { if (!ok) throw Error(label); }
    check(!args.length || write, 'Expected no options or --write');
    const file = name => path.join(directory, '..', 'results', name);
    const read = name => fs.readFileSync(file(name), 'utf8').replace(/\r\n/g, '\n');
    function artifact(name, text) {
        if (write) fs.writeFileSync(file(name), text);
        else check(read(name) === text, 'Stale result ' + name);
    }
    function result(name, records) {
        const keys = Object.keys(records[0]);
        const format = x => {
            if (typeof x === 'number') {
                check(Number.isFinite(x), 'Nonfinite value');
                return String(Number(x.toFixed(10)));
            }
            check(typeof x === 'string' && !/[",\n\r]/.test(x), 'Invalid cell');
            return x;
        };
        const rows = records.map(r => keys.map(k => format(r[k])).join(','));
        const csv = [keys.join(','), ...rows].join('\n') + '\n';
        artifact(name, csv);
    }
    function table(name, columns) {
        const [header, ...lines] = read(name).trim().split('\n');
        const keys = header.split(',');
        check(new Set(keys).size === keys.length && columns.every(k => keys.includes(k)), 'Invalid header ' + name);
        return lines.map(line => {
            const fields = line.split(',');
            check(fields.length === keys.length, 'Malformed row ' + name);
            return Object.fromEntries(keys.map((k,i) => [k,fields[i]]));
        });
    }
    return {check, result, table, artifact};
};
