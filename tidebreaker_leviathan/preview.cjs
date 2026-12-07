// Keep the original command available after moving the shared exporter.
process.argv.splice(2, 0, 'tidebreaker_leviathan');
require('../preview.cjs');
