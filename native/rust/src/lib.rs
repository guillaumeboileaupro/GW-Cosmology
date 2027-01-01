// SPDX-License-Identifier: GPL-3.0-only
//! Detector-independent double-break model and total one-sided strain.
use std::{f64::consts::PI, thread};

#[derive(Debug,Clone,Copy,PartialEq,Eq)]
pub enum Error { Domain, Range, Allocation, Worker }

#[derive(Debug,Clone,Copy)]
pub struct PhaseTransition {
    pub peak_hz: f64,
    pub omega_peak: f64,
    pub break_ratio: f64,
    pub intermediate_slope: f64,
    pub hubble_s_inv: f64,
}

fn positive(v: f64) -> Result<f64,Error> {
    if v.is_finite() && v>0. { Ok(v) } else { Err(Error::Domain) }
}
fn checked_exp(v: f64) -> Result<f64,Error> {
    let x=v.exp();
    if x.is_finite() { Ok(x) } else { Err(Error::Range) }
}
fn logsum(a: f64,b: f64) -> f64 {
    a.max(b)+(a.min(b)-a.max(b)).exp().ln_1p()
}

impl PhaseTransition {
    pub fn log_omega(self,f: f64) -> Result<f64,Error> {
        let x=positive(f)?.ln()-positive(self.peak_hz)?.ln();
        let log_peak=positive(self.omega_peak)?.ln();
        let r=positive(self.break_ratio)?;
        let b=self.intermediate_slope;
        if r>1. || !b.is_finite() || b<=-4. || b>=9. {return Err(Error::Domain);}
        let r4=r.powi(4);
        let m=(9.*r4+b)/(1.+r4);
        let remaining=b+4.-m;
        if m<=0. || remaining<=0. {return Err(Error::Domain);}
        if x==0. {return Ok(log_peak);}
        let first=r4.ln_1p()-logsum(4.*r.ln(),4.*x);
        let second=(b+4.).ln()-logsum(remaining.ln(),m.ln()+2.*x);
        let result=log_peak+9.*x+(9.-b)/4.*first+(b+4.)/2.*second;
        if result.is_finite() {Ok(result)} else {Err(Error::Range)}
    }
    pub fn evaluate(self,f: f64) -> Result<(f64,f64),Error> {
        let omega=checked_exp(self.log_omega(f)?)?;
        Ok((omega,omega_to_strain(f,omega,self.hubble_s_inv)?))
    }
}

/// One-sided total strain PSD. H0 is a parameter, not a constant.
pub fn omega_to_strain(f: f64,omega: f64,h: f64) -> Result<f64,Error> {
    positive(f)?;positive(h)?;
    if !omega.is_finite() || omega<0. {return Err(Error::Domain);}
    if omega==0. {return Ok(0.);}
    checked_exp((3./(2.*PI*PI)).ln()+2.*h.ln()+omega.ln()-3.*f.ln())
}

pub fn strain_to_omega(f:f64,sh:f64,h:f64) -> Result<f64,Error> {
    positive(f)?;positive(h)?;
    if !sh.is_finite() || sh<0. {return Err(Error::Domain);}
    if sh==0. {return Ok(0.);}
    checked_exp((2.*PI*PI/3.).ln()+3.*f.ln()+sh.ln()-2.*h.ln())
}

/// Dimensionless h_c=sqrt(f*S_h) from the one-sided total strain PSD.
pub fn strain_to_characteristic(f:f64,sh:f64) -> Result<f64,Error> {
    positive(f)?;
    if !sh.is_finite() || sh<0. {return Err(Error::Domain);}
    if sh==0. {return Ok(0.);}
    checked_exp((f.ln()+sh.ln())/2.)
}

pub fn characteristic_to_strain(f:f64,hc:f64) -> Result<f64,Error> {
    positive(f)?;
    if !hc.is_finite() || hc<0. {return Err(Error::Domain);}
    if hc==0. {return Ok(0.);}
    checked_exp(2.*hc.ln()-f.ln())
}

/// h_c=sqrt(3*Omega/(2*pi^2))*H0/f without an intermediate PSD.
pub fn omega_to_characteristic(f:f64,omega:f64,h:f64) -> Result<f64,Error> {
    positive(f)?;positive(h)?;
    if !omega.is_finite() || omega<0. {return Err(Error::Domain);}
    if omega==0. {return Ok(0.);}
    checked_exp(((3./(2.*PI*PI)).ln()+omega.ln())/2.+h.ln()-f.ln())
}

pub fn characteristic_to_omega(f:f64,hc:f64,h:f64) -> Result<f64,Error> {
    positive(f)?;positive(h)?;
    if !hc.is_finite() || hc<0. {return Err(Error::Domain);}
    if hc==0. {return Ok(0.);}
    checked_exp((2.*PI*PI/3.).ln()+2.*(f.ln()+hc.ln()-h.ln()))
}

/// Independent frequency slices, bounded worker count and deterministic output.
pub fn phase_transition_grid(f:&[f64],p:PhaseTransition,workers:usize)
    -> Result<Vec<(f64,f64)>,Error> {
    if f.is_empty() || workers==0 || workers>256
        || f.windows(2).any(|w|w[0]>=w[1]) {return Err(Error::Domain);}
    let mut out=Vec::new();
    out.try_reserve_exact(f.len()).map_err(|_|Error::Allocation)?;
    out.resize(f.len(),(0.,0.));
    let chunk=f.len().div_ceil(workers);
    thread::scope(|scope| {
        let mut handles=Vec::new();
        for (freq,results) in f.chunks(chunk).zip(out.chunks_mut(chunk)) {
            handles.push(thread::Builder::new().spawn_scoped(scope,move || {
                for (&x,y) in freq.iter().zip(results) { *y=p.evaluate(x)?; }
                Ok::<(),Error>(())
            }).map_err(|_|Error::Worker)?);
        }
        for handle in handles { handle.join().map_err(|_|Error::Worker)??; }
        Ok::<(),Error>(())
    })?;
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn peak_roundtrip_and_parallel() {
        let p=PhaseTransition {peak_hz:0.003,omega_peak:1e-10,break_ratio:0.3,
            intermediate_slope:1.,hubble_s_inv:2.2e-18};
        let f=[0.0001,0.001,0.003,0.01,0.1];
        let a=phase_transition_grid(&f,p,1).unwrap();
        let b=phase_transition_grid(&f,p,4).unwrap();
        assert_eq!(a,b);
        assert!((a[2].0/p.omega_peak-1.).abs()<1e-13);
        for (&freq,(omega,sh)) in f.iter().zip(a) {
            assert!((strain_to_omega(freq,sh,p.hubble_s_inv).unwrap()/omega-1.).abs()<1e-12);
        }
        assert!(phase_transition_grid(&[0.,0.2],p,1).is_err());
    }
    #[test]
    fn characteristic_strain_conventions() {
        // H0=pi, Omega=2/3 makes 3*H0^2*Omega/(2*pi^2)=1.
        let close=|a:f64,b:f64| assert!((a/b-1.).abs()<2e-13,"{a} {b}");
        close(omega_to_characteristic(2.,2./3.,PI).unwrap(),0.5);
        close(omega_to_strain(2.,2./3.,PI).unwrap(),0.125);
        for f in [1e-9,1e-3,1e3] {
            let hc=omega_to_characteristic(f,1e-10,2.2e-18).unwrap();
            let sh=omega_to_strain(f,1e-10,2.2e-18).unwrap();
            close(strain_to_characteristic(f,sh).unwrap(),hc);
            close(characteristic_to_strain(f,hc).unwrap(),sh);
            close(characteristic_to_omega(f,hc,2.2e-18).unwrap(),1e-10);
        }
        assert_eq!(omega_to_characteristic(1.,0.,1.),Ok(0.));
        assert_eq!(omega_to_characteristic(1.,1.,0.),Err(Error::Domain));
        assert_eq!(characteristic_to_omega(1.,-1.,1.),Err(Error::Domain));
        assert_eq!(characteristic_to_strain(1.,1e200),Err(Error::Range));
    }
}
