import { TestBed } from '@angular/core/testing';
import { ThemeService } from './theme.service';

describe('ThemeService', () => {
  let service: ThemeService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(ThemeService);
    localStorage.clear();
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should toggle dark mode', () => {
    const initial = service.isDark();
    service.toggleTheme();
    expect(service.isDark()).toBe(!initial);
  });

  it('should persist theme preference', () => {
    service.setDarkMode(true);
    expect(localStorage.getItem('theme')).toBe('dark');
  });
});
