// Camera travel in fractions of the original sensor. The unit square of
// pointer offsets is the domain also used by the offline depth fit.
export const baselineFor = (slug) =>
  slug === 'jun' ? 0.0043 : slug === 'gate' ? 0.015 : 0.0091
export const verticalTravel = 0.83
