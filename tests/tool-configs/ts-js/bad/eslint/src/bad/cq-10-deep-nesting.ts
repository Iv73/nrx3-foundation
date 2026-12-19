// expect: max-depth
interface Invoice {
  readonly due: Date;
  readonly paid: boolean;
}

interface Account {
  readonly invoices: readonly Invoice[];
}

export function firstOverdue(
  accounts: readonly Account[],
  today: Date,
): Date | undefined {
  for (const account of accounts) {
    for (const invoice of account.invoices) {
      if (!invoice.paid) {
        if (invoice.due < today) {
          if (invoice.due.getFullYear() === today.getFullYear()) {
            return invoice.due;
          }
        }
      }
    }
  }
  return undefined;
}
