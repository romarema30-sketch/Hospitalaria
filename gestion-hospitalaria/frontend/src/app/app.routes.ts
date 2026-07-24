import { Routes } from '@angular/router';
import { authGuard } from './core/auth.guard';

export const rutas: Routes = [
  { path: 'login', loadComponent: () => import('./pages/login.component').then(m => m.LoginComponent) },
  { path: 'panel', canActivate: [authGuard], loadComponent: () => import('./pages/panel.component').then(m => m.PanelComponent) },
  { path: 'pacientes', canActivate: [authGuard], loadComponent: () => import('./pages/pacientes.component').then(m => m.PacientesComponent) },
  { path: 'citas', canActivate: [authGuard], loadComponent: () => import('./pages/citas.component').then(m => m.CitasComponent) },
  { path: 'farmacia', canActivate: [authGuard], loadComponent: () => import('./pages/farmacia.component').then(m => m.FarmaciaComponent) },
  { path: 'bitacora', canActivate: [authGuard], loadComponent: () => import('./pages/bitacora.component').then(m => m.BitacoraComponent) },
  { path: '', pathMatch: 'full', redirectTo: 'panel' },
  { path: '**', redirectTo: 'panel' }
];
