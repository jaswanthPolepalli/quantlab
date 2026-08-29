import type { Researcher } from "@/types";

export const RESEARCHERS: Researcher[] = [
  {
    id: "res-001",
    name: "Dr. Arjun Mehta",
    role: "Principal Quant Researcher",
    email: "arjun.mehta@quantlab.io",
  },
  {
    id: "res-002",
    name: "Sofia Vasquez",
    role: "Senior Quantitative Analyst",
    email: "sofia.vasquez@quantlab.io",
  },
  {
    id: "res-003",
    name: "James Okafor",
    role: "Research Engineer",
    email: "james.okafor@quantlab.io",
  },
  {
    id: "res-004",
    name: "Yuki Tanaka",
    role: "Data Scientist",
    email: "yuki.tanaka@quantlab.io",
  },
  {
    id: "res-005",
    name: "Elena Kowalski",
    role: "Quantitative Strategist",
    email: "elena.kowalski@quantlab.io",
  },
];

export const CURRENT_USER = RESEARCHERS[0]!;
