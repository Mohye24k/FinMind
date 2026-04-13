import { api } from './client';

export type TableInfo = {
  name: string;
  index_count: number;
  indexes: string[];
};

export type DbHealthResponse = {
  status: 'healthy' | 'unhealthy';
  table_count: number;
  total_indexes: number;
  tables: TableInfo[];
};

export type TableRowCount = {
  name: string;
  row_count: number;
};

export async function getDbHealth(): Promise<DbHealthResponse> {
  return api<DbHealthResponse>('/db-health');
}

export async function listDbTables(): Promise<TableRowCount[]> {
  return api<TableRowCount[]>('/db-health/tables');
}
