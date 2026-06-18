import { Component, inject, OnInit } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { DocumentViewerComponent } from '../../../shared/components/document-viewer/document-viewer.component';
import { ProjectService } from '../../../core/services/project.service';

@Component({
  selector: 'app-brd-viewer',
  standalone: true,
  imports: [RouterLink, MatButtonModule, MatIconModule, DocumentViewerComponent],
  template: `
    <a mat-button [routerLink]="['/projects', projectId]"><mat-icon>arrow_back</mat-icon> Back</a>
    <app-document-viewer
      title="Business Requirements Document (BRD)"
      [content]="content"
      [loading]="loading"
      [renderedContent]="content"
      [onExport]="exportDoc.bind(this)"
    />
  `,
})
export class BrdViewerComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private projectService = inject(ProjectService);

  projectId = '';
  content = '';
  loading = true;

  ngOnInit(): void {
    this.projectId = this.route.snapshot.paramMap.get('id')!;
    this.projectService.getDocument(this.projectId, 'brd').subscribe({
      next: (doc) => { this.content = doc.latest_content || ''; this.loading = false; },
      error: () => { this.loading = false; },
    });
  }

  exportDoc(format: 'pdf' | 'docx'): void {
    this.projectService.exportDocument(this.projectId, 'brd', format).subscribe((blob) => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `brd.${format === 'pdf' ? 'pdf' : 'docx'}`;
      a.click();
    });
  }
}
