import type { Metadata } from "next";
import { ResearchDashboard } from "@/components/research/ResearchDashboard";

export const metadata: Metadata = { title: "Research" };

export default function ResearchPage() {
  return <ResearchDashboard />;
}
