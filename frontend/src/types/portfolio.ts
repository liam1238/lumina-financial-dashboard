export interface ViolationCounts {
  error: number;
  warning: number;
}

export interface ClientSummary {
  client_id: string;
  portfolio_value: number;
  holdings_count: number;
  violation_counts: ViolationCounts;
}

export interface Holding {
  isin: string;
  quantity: number;
  average_cost: number;
  market_price: number;
  market_value: number;
  realized_pnl: number;
  unrealized_pnl: number;
}

export interface Portfolio {
  client_id: string;
  total_market_value: number;
  total_realized_pnl: number;
  total_unrealized_pnl: number;
  holdings: Holding[];
}
