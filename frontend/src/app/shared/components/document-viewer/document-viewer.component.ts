import { Component, Input } from '@angular/core';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

@Component({
  selector: 'app-document-viewer',
  standalone: true,
  imports: [MatCardModule, MatButtonModule, MatIconModule, MatProgressSpinnerModule],
  template: `
    @if (loading) {
      <mat-spinner diameter="48" />
    } @else if (content) {
      <mat-card>
        <mat-card-header>
          <mat-card-title>{{ title }}</mat-card-title>
          <div class="export-actions">
            <button mat-stroked-button (click)="onExport('pdf')"><mat-icon>picture_as_pdf</mat-icon> PDF</button>
            <button mat-stroked-button (click)="onExport('docx')"><mat-icon>description</mat-icon> DOCX</button>
          </div>
        </mat-card-header>
        <mat-card-content>
          <div class="markdown-content" [innerHTML]="renderedContent"></div>
        </mat-card-content>
      </mat-card>
    } @else {
      <mat-card>
        <mat-card-content>
          <p>No document generated yet. Go to the project page and run the workflow generator.</p>
        </mat-card-content>
      </mat-card>
    }
  `,
  styles: [`
    mat-card-header { display: flex; justify-content: space-between; align-items: center; }
    .export-actions { display: flex; gap: 8px; margin-left: auto; }
    .markdown-content { white-space: pre-wrap; font-family: inherit; }
  `],
})
export class DocumentViewerComponent {
  @Input() title = 'Document';
  @Input() content = '';
  @Input() loading = false;
  @Input() renderedContent = '';
  @Input() onExport: (format: 'pdf' | 'docx') => void = () => {};
}
