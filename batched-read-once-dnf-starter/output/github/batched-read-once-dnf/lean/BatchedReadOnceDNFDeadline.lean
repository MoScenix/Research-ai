import Std

namespace BatchedReadOnceDNF.Deadline

/-- Scaled excess 2^(N-1) times the cost gap.  The two child gaps are for
the length-preserving branch and the branch skipping d unused bits.
The latter may be a terminal state, represented by the gap zero. -/
theorem scaled_branch_sum (d m : Nat) (gap regular early : Rat)
    (split : 2 * gap = regular + early) :
    (2:Rat)^(m+d+1) * gap =
      2^(m+d) * regular + 2^d * (2^m * early) := by
  have add : (2:Rat)^(m+d) = 2^m * 2^d := by
    clear split
    induction d with
    | zero => simp
    | succ d ih => rw [← Nat.add_assoc, Rat.pow_succ, ih, Rat.pow_succ, Rat.mul_assoc]
  rw [Rat.pow_succ, add]
  grind

/-- A competing batch that prematurely probes a strictly longer term
after a one cannot do better than this conditional lower bound. -/
theorem pair_penalty (a : Nat) (loss yes no : Rat)
    (decompose : 2 * loss = yes + no)
    (onOne : 1 ≤ (2:Rat)^a * yes) (onZero : 0 ≤ no) :
    1 ≤ (2:Rat)^(a+1) * loss := by
  have pos : 0 ≤ (2:Rat)^a := Rat.pow_nonneg (by decide)
  have h := Rat.mul_nonneg pos onZero
  rw [Rat.pow_succ, Rat.mul_assoc, decompose, Rat.mul_add]
  grind

/-- The induction used for one missing round, abstracting away the
Bellman argument. At N = n+2 bits, every competitor pays at least
one scaled unit, and the serial first bit propagates the previous gap. -/
theorem one_missing (v : Nat → Rat) (base : v 0 = 1)
    (step : ∀ n, v (n+1) ≤ v n ∧ min 1 (v n) ≤ v (n+1)) :
    ∀ n, v n = 1 := by
  intro n
  induction n with
  | zero => exact base
  | succ n ih =>
    obtain ⟨hi, lo⟩ := step n
    rw [ih] at hi lo
    rw [show min (1:Rat) 1 = 1 by decide] at lo
    exact Rat.le_antisymm hi lo

/-- In the scaled recurrence a term with width w > 1 has one branch
preserving the deficit and one reducing it by w-1. -/
theorem deficit_update (size k w : Nat) (valid : k < size)
    (costly : 1 < w) :
    size - 1 - (size - k - 1) = k ∧
    size - w - (size - k - 1) = k - (w - 1) := by
  omega

#print axioms scaled_branch_sum
#print axioms pair_penalty
#print axioms one_missing
#print axioms deficit_update

end BatchedReadOnceDNF.Deadline
