import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import {
  Document,
  GenerationResponse,
  Project,
  ProjectListResponse,
  Requirement,
  TestCase,
  TraceabilityLink,
  UserStory,
} from '../../models';
import { AuthService } from './auth.service';

@Injectable({ providedIn: 'root' })
export class ProjectService {
  private http = inject(HttpClient);
  private auth = inject(AuthService);

  private headers() {
    return { headers: this.auth.getAuthHeaders() };
  }

  getProjects(search?: string, page = 1): Observable<ProjectListResponse> {
    let params = new HttpParams().set('page', page).set('page_size', '20');
    if (search) params = params.set('search', search);
    return this.http.get<ProjectListResponse>(`${environment.apiUrl}/projects`, { ...this.headers(), params });
  }

  getProject(id: string): Observable<Project> {
    return this.http.get<Project>(`${environment.apiUrl}/projects/${id}`, this.headers());
  }

  createProject(data: Partial<Project>): Observable<Project> {
    return this.http.post<Project>(`${environment.apiUrl}/projects`, data, this.headers());
  }

  updateProject(id: string, data: Partial<Project>): Observable<Project> {
    return this.http.put<Project>(`${environment.apiUrl}/projects/${id}`, data, this.headers());
  }

  deleteProject(id: string): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${environment.apiUrl}/projects/${id}`, this.headers());
  }

  archiveProject(id: string): Observable<Project> {
    return this.http.post<Project>(`${environment.apiUrl}/projects/${id}/archive`, {}, this.headers());
  }

  createRequirement(projectId: string, data: { title: string; content: string; source_type?: string }): Observable<Requirement> {
    return this.http.post<Requirement>(`${environment.apiUrl}/projects/${projectId}/requirements`, data, this.headers());
  }

  uploadRequirement(projectId: string, title: string, file: File): Observable<Requirement> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post<Requirement>(
      `${environment.apiUrl}/projects/${projectId}/requirements/upload?title=${encodeURIComponent(title)}`,
      formData,
      this.headers()
    );
  }

  getRequirements(projectId: string): Observable<Requirement[]> {
    return this.http.get<Requirement[]>(`${environment.apiUrl}/projects/${projectId}/requirements`, this.headers());
  }

  getDocument(projectId: string, documentType: string): Observable<Document> {
    return this.http.get<Document>(`${environment.apiUrl}/projects/${projectId}/documents/${documentType}`, this.headers());
  }

  getUserStories(projectId: string): Observable<UserStory[]> {
    return this.http.get<UserStory[]>(`${environment.apiUrl}/projects/${projectId}/user-stories`, this.headers());
  }

  getTestCases(projectId: string): Observable<TestCase[]> {
    return this.http.get<TestCase[]>(`${environment.apiUrl}/projects/${projectId}/test-cases`, this.headers());
  }

  getTraceability(projectId: string): Observable<{ project_id: string; links: TraceabilityLink[] }> {
    return this.http.get<{ project_id: string; links: TraceabilityLink[] }>(
      `${environment.apiUrl}/projects/${projectId}/traceability`,
      this.headers()
    );
  }

  generate(projectId: string, type: string, asyncMode = false): Observable<GenerationResponse> {
    const endpoints: Record<string, string> = {
      brd: 'brd',
      prd: 'prd',
      userstories: 'userstories',
      devprompt: 'devprompt',
      testcases: 'testcases',
    };
    return this.http.post<GenerationResponse>(
      `${environment.apiUrl}/generate/${endpoints[type]}`,
      { project_id: projectId, async_mode: asyncMode },
      this.headers()
    );
  }

  exportDocument(projectId: string, documentType: string, format: 'pdf' | 'docx'): Observable<Blob> {
    return this.http.post(
      `${environment.apiUrl}/export/${format}`,
      { project_id: projectId, document_type: documentType, format },
      { ...this.headers(), responseType: 'blob' }
    );
  }
}
