import { cn } from "@/lib/utils";

interface AvatarProps {
  name: string;
  size?: "xs" | "sm" | "md" | "lg";
  className?: string;
}

function getInitials(name: string): string {
  const parts = name.split(" ");
  if (parts.length >= 2) {
    return `${parts[0]![0]}${parts[parts.length - 1]![0]}`.toUpperCase();
  }
  return name.slice(0, 2).toUpperCase();
}

function getColor(name: string): string {
  const colors = [
    "bg-[#6366f1]/20 text-[#818cf8]", // indigo
    "bg-[#8b5cf6]/20 text-[#a78bfa]", // violet
    "bg-[#ec4899]/20 text-[#f472b6]", // pink
    "bg-[#14b8a6]/20 text-[#2dd4bf]", // teal
    "bg-[#f59e0b]/20 text-[#fbbf24]", // amber
    "bg-[#10b981]/20 text-[#34d399]", // emerald
    "bg-[#3b82f6]/20 text-[#60a5fa]", // blue
    "bg-[#f43f5e]/20 text-[#fb7185]", // rose
  ];
  let hash = 0;
  for (let i = 0; i < name.length; i++) {
    hash = name.charCodeAt(i) + ((hash << 5) - hash);
  }
  return colors[Math.abs(hash) % colors.length]!;
}

const SIZE_MAP = {
  xs: "h-5 w-5 text-[10px]",
  sm: "h-6 w-6 text-[10px]",
  md: "h-8 w-8 text-xs",
  lg: "h-10 w-10 text-sm",
};

export function Avatar({ name, size = "md", className }: AvatarProps) {
  const initials = getInitials(name);
  const color = getColor(name);

  return (
    <div
      className={cn(
        "rounded-full flex items-center justify-center font-semibold shrink-0",
        SIZE_MAP[size],
        color,
        className
      )}
      title={name}
      aria-label={name}
    >
      {initials}
    </div>
  );
}
