import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { AuthService } from './core/auth.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, RouterOutlet, RouterLink, RouterLinkActive],
  template: `
    <header *ngIf="auth.autenticado()">
      <div class="marca">
        <span class="pulso"></span>
        <strong>Gestion Hospitalaria</strong>
      </div>
      <nav>
        <a routerLink="/panel" routerLinkActive="activo">Panel</a>
        <a routerLink="/pacientes" routerLinkActive="activo">Pacientes</a>
        <a routerLink="/citas" routerLinkActive="activo">Citas</a>
        <a routerLink="/farmacia" routerLinkActive="activo">Farmacia</a>
        <a *ngIf="auth.esAdmin()" routerLink="/bitacora" routerLinkActive="activo">Bitacora</a>
      </nav>
      <div class="usuario">
        <span>{{ auth.nombre() }} &middot; {{ auth.rol() }}</span>
        <button class="secundario" (click)="salir()">Cerrar sesion</button>
      </div>
    </header>
    <main><router-outlet></router-outlet></main>
  `,
  styles: [`
    header {
      display: flex; align-items: center; gap: 1.5rem; flex-wrap: wrap;
      background: #fff; border-bottom: 1px solid var(--linea); padding: .8rem 1.5rem;
    }
    .marca { display: flex; align-items: center; gap: .55rem; }
    .pulso {
      width: 10px; height: 10px; border-radius: 50%; background: var(--verde);
      box-shadow: 0 0 0 0 rgba(15,107,92,.5); animation: latido 2.4s infinite;
    }
    @keyframes latido {
      0% { box-shadow: 0 0 0 0 rgba(15,107,92,.45); }
      70% { box-shadow: 0 0 0 9px rgba(15,107,92,0); }
      100% { box-shadow: 0 0 0 0 rgba(15,107,92,0); }
    }
    @media (prefers-reduced-motion: reduce) { .pulso { animation: none; } }
    nav { display: flex; gap: .3rem; flex: 1; flex-wrap: wrap; }
    nav a {
      padding: .4rem .8rem; border-radius: 7px; text-decoration: none;
      color: var(--tinta-suave); font-weight: 500; font-size: .9rem;
    }
    nav a.activo { background: var(--verde-claro); color: var(--verde); }
    .usuario { display: flex; align-items: center; gap: .8rem; font-size: .84rem; color: var(--tinta-suave); }
    main { max-width: 1180px; margin: 0 auto; padding: 1.5rem; }
  `]
})
export class AppComponent {
  auth = inject(AuthService);
  private router = inject(Router);
  salir(): void { this.auth.cerrarSesion(); this.router.navigate(['/login']); }
}
