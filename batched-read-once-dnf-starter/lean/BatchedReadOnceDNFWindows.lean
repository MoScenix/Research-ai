import Std

namespace BatchedReadOnceDNF.Windows

/-- Total probes over all 2^w inputs, stopping at the first batch with a zero.
The list gives positive or zero batch sizes on the all-ones branch. -/
def fairWork (w : Nat) : List Nat → Nat
  | [] => 0
  | k :: ks => k * 2 ^ w + fairWork (w - k) ks

/-- The same total restricted to the 2^w - 1 false inputs. -/
def falseWork (w : Nat) : List Nat → Nat
  | [] => 0
  | k :: ks => k * (2 ^ w - 1) + falseWork (w - k) ks

theorem fair_eq_false_plus_depth (w : Nat) (ds : List Nat) :
    fairWork w ds = falseWork w ds + ds.sum := by
  induction ds generalizing w with
  | nil => simp [fairWork, falseWork]
  | cons k ks ih =>
    have hp : 0 < (2 : Nat)^w := Nat.pow_pos (by decide)
    have split : k * 2^w = k * (2^w - 1) + k := by
      calc
        k * 2^w = k * ((2^w - 1) + 1) := by congr 1; omega
        _ = _ := by rw [Nat.mul_add, Nat.mul_one]
    simp only [fairWork, falseWork, List.sum_cons, ih, split]
    omega

/-- Unnormalized inequality, stronger than the half-cost bound after
dividing by the respective input counts. Valid also for partial schedules. -/
theorem fair_le_twice_false (w : Nat) (ds : List Nat) (fits : ds.sum ≤ w) :
    fairWork w ds ≤ 2 * falseWork w ds := by
  have lower : ds.sum ≤ falseWork w ds := by
    induction ds generalizing w with
    | nil => simp [falseWork]
    | cons k ks ih =>
      simp only [List.sum_cons] at fits ⊢
      have tail := ih (w - k) (by omega)
      have first : k ≤ k * (2^w - 1) := by
        by_cases h : k = 0
        · simp [h]
        have hp : 2^1 ≤ (2 : Nat)^w := Nat.pow_le_pow_right (by decide) (by omega)
        exact Nat.le_trans (by simp : k ≤ k * 1)
          (Nat.mul_le_mul_left k (by omega))
      exact Nat.add_le_add first tail
  rw [fair_eq_false_plus_depth]
  omega

/-- If the two end scales contain the same spend, their indices differ by
less than h. The right inequality is strict even at a power-of-two endpoint. -/
theorem window_span (x a b h : Nat) (hi : 2^b ≤ x) (lo : x < 2^h * 2^a) :
    b < a + h := by
  apply Classical.byContradiction
  intro hbad
  have pow : (2 : Nat)^(h+a) ≤ 2^b :=
    Nat.pow_le_pow_right (by decide) (by omega)
  rw [Nat.pow_add] at pow
  omega

private theorem count_between (js : List Nat) (a b : Nat)
    (sorted : js.Pairwise (· < ·)) (inside : ∀ j ∈ js, a ≤ j ∧ j < b) :
    js.length ≤ b - a := by
  induction js generalizing a with
  | nil => simp
  | cons j js ih =>
    obtain ⟨increasing, tail⟩ := List.pairwise_cons.mp sorted
    obtain ⟨left, right⟩ := inside j (by simp)
    have rest := ih (j + 1) tail (by
      intro i hi
      exact ⟨increasing i hi, (inside i (by simp [hi])).2⟩)
    simp only [List.length_cons]
    omega

/-- A spend belongs to at most h distinct windows [2^j, 2^(j+h)).
For rational bounds first scale the spend, then take its floor. -/
theorem overlap_bound (x h : Nat) (js : List Nat) (sorted : js.Pairwise (· < ·))
    (active : ∀ j ∈ js, 2^j ≤ x ∧ x < 2^h * 2^j) : js.length ≤ h := by
  cases js with
  | nil => simp
  | cons a js =>
    have lo := (active a (by simp)).2
    have inc := (List.pairwise_cons.mp sorted).1
    have bound := count_between (a :: js) a (a + h) sorted (by
      intro j hj
      refine ⟨?_, window_span x a j h (active j hj).1 lo⟩
      rcases List.mem_cons.mp hj with rfl | ht
      · exact Nat.le_refl _
      · exact Nat.le_of_lt (inc j ht))
    omega

#print axioms fair_eq_false_plus_depth
#print axioms fair_le_twice_false
#print axioms window_span
#print axioms overlap_bound

end BatchedReadOnceDNF.Windows
