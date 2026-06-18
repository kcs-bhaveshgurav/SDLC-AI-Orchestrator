# Database Schema

## Entity Relationship Overview

```
users ──► roles ──► permissions
  │
  └──► projects ──► requirements
              ├──► documents ──► document_versions
              ├──► ai_generations
              ├──► user_stories
              ├──► test_cases
              └──► traceability_links

users ──► audit_logs
```

## Tables

### users
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| email | VARCHAR(255) | UNIQUE, NOT NULL, INDEX |
| hashed_password | VARCHAR(255) | |
| full_name | VARCHAR(255) | NOT NULL |
| google_id | VARCHAR(255) | UNIQUE, INDEX |
| role_id | INTEGER | FK → roles.id |
| is_active | BOOLEAN | DEFAULT true |
| created_at | TIMESTAMPTZ | |
| updated_at | TIMESTAMPTZ | |

### roles
| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PK, AUTO |
| name | VARCHAR(50) | UNIQUE, NOT NULL, INDEX |
| description | VARCHAR(255) | |

### permissions
| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PK, AUTO |
| role_id | INTEGER | FK → roles.id CASCADE |
| name | VARCHAR(100) | NOT NULL, INDEX |
| description | VARCHAR(255) | |
| | | UNIQUE(role_id, name) |

### projects
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| name | VARCHAR(255) | NOT NULL, INDEX |
| description | TEXT | |
| industry | VARCHAR(100) | |
| technology_stack | TEXT | |
| client_name | VARCHAR(255) | |
| client_email | VARCHAR(255) | |
| client_company | VARCHAR(255) | |
| status | ENUM | active/archived/deleted, INDEX |
| created_by | UUID | FK → users.id |
| created_at | TIMESTAMPTZ | |
| updated_at | TIMESTAMPTZ | |

**Indexes**: `(status, created_at)`

### requirements
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| project_id | UUID | FK → projects.id CASCADE |
| version | INTEGER | NOT NULL |
| title | VARCHAR(255) | NOT NULL |
| content | TEXT | NOT NULL |
| source_type | ENUM | text/markdown/meeting_notes/pdf/docx/upload |
| original_filename | VARCHAR(255) | |
| file_path | VARCHAR(500) | |
| change_summary | TEXT | |
| is_current | BOOLEAN | INDEX |
| created_by | UUID | FK → users.id |
| created_at | TIMESTAMPTZ | |

**Indexes**: `(project_id, version)`

### documents
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| project_id | UUID | FK → projects.id CASCADE |
| document_type | ENUM | requirement_analysis/brd/prd/user_story/dev_prompt/test_case |
| title | VARCHAR(255) | NOT NULL |
| current_version | INTEGER | |
| created_at | TIMESTAMPTZ | |
| updated_at | TIMESTAMPTZ | |

**Indexes**: `(project_id, document_type)`

### document_versions
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| document_id | UUID | FK → documents.id CASCADE |
| version | INTEGER | NOT NULL |
| content | TEXT | NOT NULL |
| metadata_json | JSONB | |
| generated_by | UUID | FK → users.id |
| ai_generation_id | UUID | FK → ai_generations.id |
| created_at | TIMESTAMPTZ | |

**Constraints**: UNIQUE(document_id, version)

### ai_generations
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| project_id | UUID | FK → projects.id CASCADE |
| generation_type | ENUM | |
| status | ENUM | pending/processing/completed/failed |
| provider | VARCHAR(50) | NOT NULL |
| model | VARCHAR(100) | NOT NULL |
| input_context | JSONB | |
| output_content | TEXT | |
| error_message | TEXT | |
| tokens_used | INTEGER | |
| duration_ms | INTEGER | |
| created_by | UUID | FK → users.id |
| created_at | TIMESTAMPTZ | |
| completed_at | TIMESTAMPTZ | |

**Indexes**: `(project_id, status)`

### user_stories
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| project_id | UUID | FK → projects.id CASCADE |
| story_id | VARCHAR(20) | NOT NULL, INDEX |
| epic | VARCHAR(255) | NOT NULL |
| title | VARCHAR(255) | NOT NULL |
| as_a | VARCHAR(255) | NOT NULL |
| i_want | TEXT | NOT NULL |
| so_that | TEXT | NOT NULL |
| acceptance_criteria | TEXT | NOT NULL |
| story_points | INTEGER | |
| priority | VARCHAR(20) | |
| document_version_id | UUID | FK → document_versions.id |

### test_cases
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| project_id | UUID | FK → projects.id CASCADE |
| test_id | VARCHAR(20) | NOT NULL, INDEX |
| category | VARCHAR(50) | NOT NULL |
| subcategory | VARCHAR(50) | |
| title | VARCHAR(255) | NOT NULL |
| description | TEXT | NOT NULL |
| preconditions | TEXT | |
| steps | TEXT | NOT NULL |
| expected_result | TEXT | NOT NULL |
| priority | VARCHAR(20) | |
| related_story_id | VARCHAR(20) | |
| document_version_id | UUID | FK → document_versions.id |

**Indexes**: `(project_id, category)`

### traceability_links
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| project_id | UUID | FK → projects.id CASCADE |
| source_type | VARCHAR(50) | NOT NULL |
| source_id | VARCHAR(50) | NOT NULL |
| target_type | VARCHAR(50) | NOT NULL |
| target_id | VARCHAR(50) | NOT NULL |
| relationship_type | VARCHAR(50) | DEFAULT 'derives_from' |
| metadata_json | JSONB | |
| created_at | TIMESTAMPTZ | |

### audit_logs
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| user_id | UUID | FK → users.id |
| action | VARCHAR(100) | NOT NULL, INDEX |
| resource_type | VARCHAR(50) | NOT NULL |
| resource_id | VARCHAR(50) | |
| details | JSONB | |
| ip_address | VARCHAR(45) | |
| user_agent | VARCHAR(500) | |
| created_at | TIMESTAMPTZ | |

**Indexes**: `(user_id, action)`
