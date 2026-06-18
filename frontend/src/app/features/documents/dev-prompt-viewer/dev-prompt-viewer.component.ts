import { Component, inject, OnInit } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatExpansionModule } from '@angular/material/expansion';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { ProjectService } from '../../../core/services/project.service';

@Component({
  selector: 'app-dev-prompt-viewer',
  standalone: true,
  imports: [RouterLink, MatCardModule, MatButtonModule, MatIconModule, MatExpansionModule, MatProgressSpinnerModule],
  template: `
    <a mat-button [routerLink]="['/projects', projectId]"><mat-icon>arrow_back</mat-icon> Back</a>
    <h1>Developer Prompts</h1>
    <p>Implementation-ready prompts for Cursor, Claude Code, Codex, and ChatGPT.</p>
    @if (loading) { <mat-spinner /> }
    @else if (prompts) {
      <mat-accordion multi>
        @for (entry of promptEntries; track entry.key) {
          <mat-expansion-panel>
            <mat-expansion-panel-header>
              <mat-panel-title>{{ entry.label }}</mat-panel-title>
            </mat-expansion-panel-header>
            <pre class="prompt-content">{{ entry.value }}</pre>
            <button mat-stroked-button (click)="copy(entry.value)"><mat-icon>content_copy</mat-icon> Copy</button>
          </mat-expansion-panel>
        }
      </mat-accordion>
    } @else {
      <mat-card><mat-card-content><p>No developer prompts generated yet.</p></mat-card-content></mat-card>
    }
  `,
  styles: [`.prompt-content { white-space: pre-wrap; background: rgba(0,0,0,0.04); padding: 16px; border-radius: 8px; }`],
})
export class DevPromptViewerComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private projectService = inject(ProjectService);

  projectId = '';
  prompts: Record<string, string> | null = null;
  promptEntries: { key: string; label: string; value: string }[] = [];
  loading = true;

  private labels: Record<string, string> = {
    architecture_prompt: 'Architecture Prompt',
    database_prompt: 'Database Prompt',
    api_prompt: 'API Prompt',
    frontend_prompt: 'Frontend Prompt',
    backend_prompt: 'Backend Prompt',
    security_prompt: 'Security Prompt',
    deployment_prompt: 'Deployment Prompt',
  };

  ngOnInit(): void {
    this.projectId = this.route.snapshot.paramMap.get('id')!;
    this.projectService.getDocument(this.projectId, 'dev_prompt').subscribe({
      next: (doc) => {
        try {
          this.prompts = JSON.parse(doc.latest_content || '{}');
          this.promptEntries = Object.entries(this.prompts!).map(([key, value]) => ({
            key, label: this.labels[key] || key, value: String(value),
          }));
        } catch { this.prompts = null; }
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });
  }

  copy(text: string): void { navigator.clipboard.writeText(text); }
}
