/**
 * ApiErrorBoundary
 *
 * Wraps any section of the UI and displays a polished error state when
 * a QuantLabApiError (or any other error) is thrown during render or query.
 *
 * Also exports `useApiError` – a hook components can call to extract a
 * user-friendly message from any caught error.
 */
"use client";

import React, { Component, type ReactNode } from "react";
import { QuantLabApiError } from "@/lib/api/errors";

// ── Error message resolver ────────────────────────────────────────────────────

export function getErrorMessage(err: unknown): {
  title: string;
  description: string;
  isRetryable: boolean;
} {
  if (err instanceof QuantLabApiError) {
    switch (err.code) {
      case "OFFLINE":
        return {
          title: "No Internet Connection",
          description:
            "You appear to be offline. Please check your network connection and try again.",
          isRetryable: true,
        };
      case "TIMEOUT":
        return {
          title: "Request Timed Out",
          description:
            "The server took too long to respond. Please try again in a moment.",
          isRetryable: true,
        };
      case "NETWORK_ERROR":
        return {
          title: "Network Error",
          description:
            "Could not reach the server. Please check your connection or try again later.",
          isRetryable: true,
        };
      case "NOT_FOUND":
        return {
          title: "Not Found",
          description: "The requested resource could not be found.",
          isRetryable: false,
        };
      case "UNAUTHORIZED":
        return {
          title: "Authentication Required",
          description: "You need to sign in to access this resource.",
          isRetryable: false,
        };
      case "FORBIDDEN":
        return {
          title: "Access Denied",
          description: "You do not have permission to access this resource.",
          isRetryable: false,
        };
      case "VALIDATION_ERROR":
        return {
          title: "Validation Error",
          description: err.message || "The submitted data is invalid.",
          isRetryable: false,
        };
      case "SERVER_ERROR":
        return {
          title: "Server Error",
          description:
            "An unexpected error occurred on the server. We're looking into it.",
          isRetryable: true,
        };
      case "EMPTY_RESPONSE":
        return {
          title: "Empty Response",
          description: "The server returned no data. Please try again.",
          isRetryable: true,
        };
      default:
        return {
          title: "Something Went Wrong",
          description: err.message || "An unexpected error occurred.",
          isRetryable: true,
        };
    }
  }

  if (err instanceof Error) {
    return {
      title: "Unexpected Error",
      description: err.message,
      isRetryable: false,
    };
  }

  return {
    title: "Unknown Error",
    description: "An unknown error occurred. Please refresh the page.",
    isRetryable: false,
  };
}

// ── ApiErrorCard ──────────────────────────────────────────────────────────────

interface ApiErrorCardProps {
  error: unknown;
  onRetry?: () => void;
  className?: string;
}

export function ApiErrorCard({ error, onRetry, className = "" }: ApiErrorCardProps) {
  const { title, description, isRetryable } = getErrorMessage(error);

  return (
    <div
      className={`flex flex-col items-center justify-center rounded-xl border border-red-800/40 bg-red-950/20 px-6 py-10 text-center ${className}`}
    >
      <div className="mb-3 text-3xl">⚠️</div>
      <h3 className="mb-1.5 text-base font-semibold text-red-300">{title}</h3>
      <p className="mb-5 max-w-sm text-sm text-zinc-400">{description}</p>
      {isRetryable && onRetry && (
        <button
          onClick={onRetry}
          className="rounded-lg bg-red-700 px-4 py-1.5 text-sm font-medium text-white hover:bg-red-600 transition-colors"
        >
          Try Again
        </button>
      )}
    </div>
  );
}

// ── ApiErrorBoundary (class component) ───────────────────────────────────────

interface BoundaryProps {
  children: ReactNode;
  fallback?: (error: unknown, reset: () => void) => ReactNode;
  onRetry?: () => void;
}

interface BoundaryState {
  error: unknown;
  hasError: boolean;
}

export class ApiErrorBoundary extends Component<BoundaryProps, BoundaryState> {
  constructor(props: BoundaryProps) {
    super(props);
    this.state = { error: null, hasError: false };
  }

  static getDerivedStateFromError(error: unknown): BoundaryState {
    return { hasError: true, error };
  }

  reset = () => {
    this.setState({ hasError: false, error: null });
    this.props.onRetry?.();
  };

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback(this.state.error, this.reset);
      }
      return (
        <ApiErrorCard
          error={this.state.error}
          onRetry={this.reset}
          className="m-4"
        />
      );
    }
    return this.props.children;
  }
}
