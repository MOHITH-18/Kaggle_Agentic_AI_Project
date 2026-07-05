import React from "react";

interface Props {
  children: React.ReactNode;
}
interface State {
  error: Error | null;
}

/**
 * Top-level error boundary. Catches render errors anywhere in the tree
 * so a single broken widget can't take down the whole dashboard.
 */
export default class ErrorBoundary extends React.Component<Props, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    console.error("Atlas render error:", error, info);
  }

  render() {
    if (this.state.error) {
      return (
        <div className="min-h-screen flex items-center justify-center p-8">
          <div className="card p-8 max-w-md text-center">
            <p className="label-eyebrow mb-2">Something broke</p>
            <h1 className="font-display text-2xl mb-2">This page hit a snag.</h1>
            <p className="text-atlas-subtext text-sm mb-4">{this.state.error.message}</p>
            <button
              onClick={() => window.location.reload()}
              className="px-4 py-2 rounded-md bg-atlas-accent text-atlas-bg font-medium hover:opacity-90"
            >
              Reload Atlas
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
