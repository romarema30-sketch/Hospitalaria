import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="pantalla">
      <div class="tarjeta caja">
        <h1>Gestion Hospitalaria</h1>
        <p class="sub">Acceso con autenticacion de dos factores</p>

        <div class="aviso" *ngIf="error()">{{ error() }}</div>

        <ng-container *ngIf="paso() === 'credenciales'">
          <div class="campo">
            <label for="email">Correo institucional</label>
            <input id="email" type="email" [(ngModel)]="email" autocomplete="username">
          </div>
          <div class="campo">
            <label for="pass">Contrasena</label>
            <input id="pass" type="password" [(ngModel)]="password" autocomplete="current-password">
          </div>
          <button (click)="entrar()" [disabled]="cargando()">
            {{ cargando() ? 'Verificando...' : 'Continuar' }}
          </button>
        </ng-container>

        <ng-container *ngIf="paso() === 'mfa'">
          <div class="campo">
            <label for="codigo">Codigo de 6 digitos de su aplicacion autenticadora</label>
            <input id="codigo" inputmode="numeric" maxlength="6" [(ngModel)]="codigo" class="codigo">
          </div>
          <button (click)="confirmar()" [disabled]="cargando()">Verificar codigo</button>
          <button class="secundario" (click)="reiniciar()">Volver</button>
        </ng-container>
      </div>
    </div>
  `,
  styles: [`
    .pantalla { min-height: 100vh; display: grid; place-items: center; padding: 1.5rem; }
    .caja { width: 100%; max-width: 380px; }
    .sub { color: var(--tinta-suave); font-size: .88rem; margin: 0 0 1.2rem; }
    .codigo { font-family: 'IBM Plex Mono', monospace; font-size: 1.4rem; letter-spacing: .35em; text-align: center; }
    button { width: 100%; margin-top: .5rem; }
  `]
})
export class LoginComponent {
  private api = inject(ApiService);
  private auth = inject(AuthService);
  private router = inject(Router);

  email = ''; password = ''; codigo = '';
  paso = signal<'credenciales' | 'mfa'>('credenciales');
  error = signal('');
  cargando = signal(false);
  private mfaToken = '';

  entrar(): void {
    this.error.set(''); this.cargando.set(true);
    this.api.login(this.email, this.password).subscribe({
      next: r => {
        this.cargando.set(false);
        if (r.requiere_mfa) { this.mfaToken = r.access_token; this.paso.set('mfa'); }
        else { this.auth.guardarSesion(r.access_token, r.rol, r.nombre); this.router.navigate(['/panel']); }
      },
      error: e => { this.cargando.set(false); this.error.set(e.error?.detail ?? 'No fue posible iniciar sesion'); }
    });
  }

  confirmar(): void {
    this.error.set(''); this.cargando.set(true);
    this.api.verificarMfa(this.mfaToken, this.codigo).subscribe({
      next: r => {
        this.cargando.set(false);
        this.auth.guardarSesion(r.access_token, r.rol, r.nombre);
        this.router.navigate(['/panel']);
      },
      error: e => { this.cargando.set(false); this.error.set(e.error?.detail ?? 'Codigo incorrecto'); }
    });
  }

  reiniciar(): void { this.paso.set('credenciales'); this.codigo = ''; this.error.set(''); }
}
