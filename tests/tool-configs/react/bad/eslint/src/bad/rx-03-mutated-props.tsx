// expect: react-hooks/immutability
import type { ReactElement } from 'react';

interface Customer {
  name: string;
}

export function CustomerName({
  customer,
}: {
  readonly customer: Customer;
}): ReactElement {
  customer.name = customer.name.trim();
  return <p>{customer.name}</p>;
}
