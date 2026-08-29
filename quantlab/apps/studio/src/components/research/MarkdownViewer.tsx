"use client";

import { cn } from "@/lib/utils";

interface MarkdownViewerProps {
  content: string;
  className?: string;
}

/**
 * Lightweight Markdown-to-HTML renderer without external dependencies.
 * Handles: headings, tables, bold/italic/code, horizontal rules, lists.
 */
function renderMarkdown(md: string): string {
  let html = md
    // Escape HTML
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  // Headings
  html = html
    .replace(/^#### (.+)$/gm, '<h4 class="md-h4">$1</h4>')
    .replace(/^### (.+)$/gm, '<h3 class="md-h3">$1</h3>')
    .replace(/^## (.+)$/gm, '<h2 class="md-h2">$1</h2>')
    .replace(/^# (.+)$/gm, '<h1 class="md-h1">$1</h1>');

  // Horizontal rule
  html = html.replace(/^---$/gm, '<hr class="md-hr" />');

  // Bold + italic
  html = html
    .replace(/\*\*\*(.+?)\*\*\*/g, "<strong><em>$1</em></strong>")
    .replace(/\*\*(.+?)\*\*/g, '<strong class="md-bold">$1</strong>')
    .replace(/\*(.+?)\*/g, "<em>$1</em>");

  // Inline code
  html = html.replace(/`([^`]+)`/g, '<code class="md-code">$1</code>');

  // Tables
  html = html.replace(
    /^\|(.+)\|\n\|[-| ]+\|\n((?:\|.+\|\n?)+)/gm,
    (_, header, rows) => {
      const ths = header
        .split("|")
        .filter(Boolean)
        .map((h: string) => `<th class="md-th">${h.trim()}</th>`)
        .join("");
      const trs = rows
        .trim()
        .split("\n")
        .map((row: string) => {
          const tds = row
            .split("|")
            .filter(Boolean)
            .map((d: string) => `<td class="md-td">${d.trim()}</td>`)
            .join("");
          return `<tr class="md-tr">${tds}</tr>`;
        })
        .join("");
      return `<table class="md-table"><thead><tr class="md-tr">${ths}</tr></thead><tbody>${trs}</tbody></table>`;
    }
  );

  // Ordered list items
  html = html.replace(/^\d+\. (.+)$/gm, '<li class="md-oli">$1</li>');
  html = html.replace(
    /(<li class="md-oli">[\s\S]+?<\/li>)(?=\n(?!<li class="md-oli">)|\n{2}|$)/g,
    '<ol class="md-ol">$1</ol>'
  );

  // Unordered list items
  html = html.replace(/^[-*] (.+)$/gm, '<li class="md-li">$1</li>');
  html = html.replace(
    /(<li class="md-li">[\s\S]+?<\/li>)(?=\n(?!<li class="md-li">)|\n{2}|$)/g,
    '<ul class="md-ul">$1</ul>'
  );

  // Paragraphs (double newlines)
  html = html
    .split(/\n{2,}/)
    .map((block) => {
      const trimmed = block.trim();
      if (!trimmed) return "";
      if (
        trimmed.startsWith("<h") ||
        trimmed.startsWith("<ul") ||
        trimmed.startsWith("<ol") ||
        trimmed.startsWith("<table") ||
        trimmed.startsWith("<hr")
      ) {
        return trimmed;
      }
      return `<p class="md-p">${trimmed.replace(/\n/g, "<br/>")}</p>`;
    })
    .join("\n");

  return html;
}

export function MarkdownViewer({ content, className }: MarkdownViewerProps) {
  const html = renderMarkdown(content);

  return (
    <div
      className={cn("md-root prose-sm", className)}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
}
