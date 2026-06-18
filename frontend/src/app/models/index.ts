export interface User {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Project {
  id: string;
  name: string;
  description?: string;
  industry?: string;
  technology_stack?: string;
  client_name?: string;
  client_email?: string;
  client_company?: string;
  status: string;
  created_by: string;
  created_at: string;
  updated_at: string;
}

export interface ProjectListResponse {
  items: Project[];
  total: number;
  page: number;
  page_size: number;
}

export interface Requirement {
  id: string;
  project_id: string;
  version: number;
  title: string;
  content: string;
  source_type: string;
  original_filename?: string;
  is_current: boolean;
  change_summary?: string;
  created_by: string;
  created_at: string;
}

export interface Document {
  id: string;
  project_id: string;
  document_type: string;
  title: string;
  current_version: number;
  created_at: string;
  updated_at: string;
  latest_content?: string;
}

export interface UserStory {
  id: string;
  story_id: string;
  epic: string;
  title: string;
  as_a: string;
  i_want: string;
  so_that: string;
  acceptance_criteria: string;
  story_points?: number;
  priority?: string;
}

export interface TestCase {
  id: string;
  test_id: string;
  category: string;
  subcategory?: string;
  title: string;
  description: string;
  preconditions?: string;
  steps: string;
  expected_result: string;
  priority?: string;
  related_story_id?: string;
}

export interface TraceabilityLink {
  id: string;
  source_type: string;
  source_id: string;
  target_type: string;
  target_id: string;
  relationship_type: string;
  metadata_json?: Record<string, unknown>;
}

export interface GenerationResponse {
  id: string;
  project_id: string;
  generation_type: string;
  status: string;
  provider: string;
  model: string;
  output_content?: string;
  error_message?: string;
  created_at: string;
  completed_at?: string;
}
