// The TEMPLATE rule of .dependency-cruiser.cjs, uncommented as a project would, on top of the kit's base rules.
const base = require('./.dependency-cruiser.cjs');

module.exports = {
  ...base,
  forbidden: [
    ...base.forbidden,
    {
      name: 'presentation-not-infrastructure',
      comment:
        'ADR 0003: the UI reaches data through the application layer, never an adapter.',
      severity: 'error',
      from: { path: '^src/presentation/' },
      to: { path: '^src/infrastructure/' },
    },
  ],
};
