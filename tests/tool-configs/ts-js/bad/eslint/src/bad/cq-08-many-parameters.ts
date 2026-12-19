// expect: @typescript-eslint/max-params
export function describeShipment(
  sender: string,
  receiver: string,
  street: string,
  city: string,
  region: string,
  country: string,
  carrier: string,
  service: string,
): string {
  return [sender, receiver, street, city, region, country, carrier, service].join(', ');
}
