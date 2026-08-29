import { create } from "zustand";

interface NavState {
  activeSection: string;
  setActiveSection: (section: string) => void;
  breadcrumbs: { label: string; href: string }[];
  setBreadcrumbs: (crumbs: { label: string; href: string }[]) => void;
}

export const useNavStore = create<NavState>()((set) => ({
  activeSection: "dashboard",
  setActiveSection: (section) => set({ activeSection: section }),
  breadcrumbs: [],
  setBreadcrumbs: (crumbs) => set({ breadcrumbs: crumbs }),
}));
