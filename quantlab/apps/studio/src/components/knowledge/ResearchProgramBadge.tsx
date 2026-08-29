"use client";

import { cn } from "@/lib/utils";
import type { ResearchProgram } from "@/types/knowledge";

interface ResearchProgramBadgeProps {
  program: Pick<ResearchProgram, "id" | "name" | "color" | "status">;
  size?: "xs" | "sm" | "md";
  showStatus?: boolean;
  className?: string;
}

export function ResearchProgramBadge({
  program,
  size = "sm",
  showStatus = false,
  className,
}: ResearchProgramBadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full font-medium border",
        size === "xs" && "text-[10px] px-1.5 py-0 leading-5",
        size === "sm" && "text-[11px] px-2 py-0.5",
        size === "md" && "text-xs px-2.5 py-1",
        className
      )}
      style={{
        backgroundColor: `${program.color}18`,
        borderColor: `${program.color}40`,
        color: program.color,
      }}
      title={program.name}
      aria-label={`Research program: ${program.name}`}
    >
      <span
        className={cn("rounded-full shrink-0", size === "xs" ? "h-1.5 w-1.5" : "h-2 w-2")}
        style={{ backgroundColor: program.color }}
      />
      <span className="truncate max-w-[120px]">
        {program.id}
      </span>
      {showStatus && (
        <span className="opacity-60">{program.status}</span>
      )}
    </span>
  );
}
