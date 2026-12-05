// The two forms of the cubic Hermite derivative of <scalar_field> potential = table, compiled
// with the flags of a build (t_twin.py: -ffp-contract=fast and =off): the form of release
// core-v0.12 and the form in differences of the node values (scalar_field.hpp, SfPotentialEval).
// Reads lines "t f0 f1 D0 D1 h" from stdin, writes "v_old dv_old d2_old v_new dv_new d2_new" in
// hexadecimal floating point.  Arithmetic only; no simulation.
#include <cstdio>
__attribute__((noinline)) void OldForm(double t, double f0, double f1, double D0, double D1,
                                       double h, double *v, double *dv, double *d2) {
  const double d0 = h*D0, d1 = h*D1;
  const double t2 = t*t, t3 = t2*t;
  *v = (2.0*t3 - 3.0*t2 + 1.0)*f0 + (t3 - 2.0*t2 + t)*d0
     + (-2.0*t3 + 3.0*t2)*f1 + (t3 - t2)*d1;
  *dv = ((6.0*t2 - 6.0*t)*f0 + (3.0*t2 - 4.0*t + 1.0)*d0
       + (-6.0*t2 + 6.0*t)*f1 + (3.0*t2 - 2.0*t)*d1)/h;
  *d2 = ((12.0*t - 6.0)*f0 + (6.0*t - 4.0)*d0 + (-12.0*t + 6.0)*f1
       + (6.0*t - 2.0)*d1)/(h*h);
}
__attribute__((noinline)) void NewForm(double t, double f0, double f1, double D0, double D1,
                                       double h, double *v, double *dv, double *d2) {
  const double df = f1 - f0;
  const double m = df/h;
  const double e0 = D0 - m, e1 = D1 - m;
  const double u = 1.0 - t;
  *v = f0 + t*df + h*t*u*(u*e0 - t*e1);
  *dv = m + u*(1.0 - 3.0*t)*e0 + t*(3.0*t - 2.0)*e1;
  *d2 = ((6.0*t - 4.0)*e0 + (6.0*t - 2.0)*e1)/h;
}
int main() {
  double t, f0, f1, D0, D1, h;
  while (std::scanf("%lf %lf %lf %lf %lf %lf", &t, &f0, &f1, &D0, &D1, &h) == 6) {
    double a[3], b[3];
    OldForm(t, f0, f1, D0, D1, h, &a[0], &a[1], &a[2]);
    NewForm(t, f0, f1, D0, D1, h, &b[0], &b[1], &b[2]);
    std::printf("%a %a %a %a %a %a\n", a[0], a[1], a[2], b[0], b[1], b[2]);
  }
  return 0;
}
