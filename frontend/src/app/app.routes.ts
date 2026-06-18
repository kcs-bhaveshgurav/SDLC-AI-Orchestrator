import { Routes } from '@angular/router';
import { authGuard } from './core/guards/auth.guard';

export const routes: Routes = [
  { path: 'login', loadComponent: () => import('./features/auth/login/login.component').then(m => m.LoginComponent) },
  {
    path: '',
    canActivate: [authGuard],
    loadComponent: () => import('./layout/main-layout/main-layout.component').then(m => m.MainLayoutComponent),
    children: [
      { path: '', redirectTo: 'dashboard', pathMatch: 'full' },
      { path: 'dashboard', loadComponent: () => import('./features/dashboard/dashboard.component').then(m => m.DashboardComponent) },
      { path: 'projects', loadComponent: () => import('./features/projects/project-list/project-list.component').then(m => m.ProjectListComponent) },
      { path: 'projects/:id', loadComponent: () => import('./features/projects/project-detail/project-detail.component').then(m => m.ProjectDetailComponent) },
      { path: 'projects/:id/requirements', loadComponent: () => import('./features/requirements/requirement-upload/requirement-upload.component').then(m => m.RequirementUploadComponent) },
      { path: 'projects/:id/brd', loadComponent: () => import('./features/documents/brd-viewer/brd-viewer.component').then(m => m.BrdViewerComponent) },
      { path: 'projects/:id/prd', loadComponent: () => import('./features/documents/prd-viewer/prd-viewer.component').then(m => m.PrdViewerComponent) },
      { path: 'projects/:id/stories', loadComponent: () => import('./features/documents/story-viewer/story-viewer.component').then(m => m.StoryViewerComponent) },
      { path: 'projects/:id/dev-prompts', loadComponent: () => import('./features/documents/dev-prompt-viewer/dev-prompt-viewer.component').then(m => m.DevPromptViewerComponent) },
      { path: 'projects/:id/qa', loadComponent: () => import('./features/documents/qa-viewer/qa-viewer.component').then(m => m.QaViewerComponent) },
      { path: 'settings', loadComponent: () => import('./features/settings/settings.component').then(m => m.SettingsComponent) },
    ],
  },
  { path: '**', redirectTo: 'dashboard' },
];
