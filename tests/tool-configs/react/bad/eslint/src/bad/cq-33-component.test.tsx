// expect: vitest/max-expects, vitest/valid-title
import { render, screen } from '@testing-library/react';
import { expect, it } from 'vitest';

function Greeting({ name }: { readonly name: string }): React.JSX.Element {
  return <p>Hello {name}</p>;
}

it('renders the name and shows a greeting', () => {
  render(<Greeting name="Ada" />);

  expect(screen.getByText('Hello Ada')).toBeDefined();
  expect(screen.queryByText('Hello Bob')).toBeNull();
  expect(screen.getAllByText(/Hello/)).toHaveLength(1);
  expect(screen.getByText(/Ada/)).toBeDefined();
});
