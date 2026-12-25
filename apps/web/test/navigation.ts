/** In-memory replacement for `next/navigation`, so that tests can follow the address. */
import { useSyncExternalStore } from "react";

let address = new URL("http://dashboard.test/overview");
const listeners = new Set<() => void>();

export function visit(path: string) {
  address = new URL(path, address);
  listeners.forEach((listener) => listener());
}

export function currentAddress() {
  return address.pathname + address.search;
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

const router = { push: visit, replace: visit, refresh() {}, back() {}, forward() {}, prefetch() {} };

export const useRouter = () => router;
export const usePathname = () => useSyncExternalStore(subscribe, () => address.pathname);
export const useSearchParams = () =>
  new URLSearchParams(useSyncExternalStore(subscribe, () => address.search));
