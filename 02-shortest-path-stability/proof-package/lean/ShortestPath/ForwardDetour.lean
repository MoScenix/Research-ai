import Std

namespace ShortestPath.ForwardDetour

/-- A segment between successive encounters with the reference path.
`source` and `target` index the reference vertices. Interior vertices of
the detour have already been removed by the path decomposition. -/
structure Segment where
  source : Nat
  target : Nat
  weight : Int
  isReference : Bool

inductive Follows : Nat → List Segment → Nat → Prop where
  | nil (vertex : Nat) : Follows vertex [] vertex
  | cons {segment : Segment} {rest : List Segment} {finish : Nat} :
      Follows segment.target rest finish →
      Follows segment.source (segment :: rest) finish

def Valid (potential : Nat → Int) (segment : Segment) : Prop :=
  0 ≤ segment.weight ∧
    (segment.isReference = true →
      segment.target = segment.source + 1 ∧
        segment.weight = potential segment.target - potential segment.source)

def IsForward (segment : Segment) : Prop :=
  segment.isReference = false ∧ segment.source < segment.target

def gap (potential : Nat → Int) (segment : Segment) : Int :=
  segment.weight + potential segment.source - potential segment.target

/-- The sum of gains through successive reference vertices is the
competitor's cost minus the corresponding reference segment's cost. -/
theorem telescoping (potential : Nat → Int) {start finish : Nat} {segments : List Segment}
    (chain : Follows start segments finish) :
    (segments.map (gap potential)).sum =
      (segments.map Segment.weight).sum + potential start - potential finish := by
  induction chain with
  | nil vertex => simp
  | @cons segment rest finish chain ih =>
      simp only [List.map_cons, List.sum_cons, gap]
      omega

theorem some_crossing {start finish cut : Nat} {segments : List Segment}
    (chain : Follows start segments finish) (startLeft : start ≤ cut)
    (finishRight : cut < finish) :
    ∃ segment ∈ segments, segment.source ≤ cut ∧ cut < segment.target := by
  induction chain with
  | nil vertex => omega
  | @cons segment rest finish chain ih =>
      by_cases across : cut < segment.target
      · exact ⟨segment, by simp, startLeft, across⟩
      · obtain ⟨later, member, left, right⟩ := ih (by omega) finishRight
        exact ⟨later, by simp [member], left, right⟩

/-- Omitting a particular reference arc forces an actual forward detour.
The cut is indexed by that arc's source vertex. -/
theorem missing_reference_arc_forces_forward
    (potential : Nat → Int) {start finish cut : Nat} {segments : List Segment}
    (chain : Follows start segments finish) (startLeft : start ≤ cut)
    (finishRight : cut < finish)
    (valid : ∀ segment ∈ segments, Valid potential segment)
    (omitted : ∀ segment ∈ segments, segment.isReference = true → segment.source ≠ cut) :
    ∃ segment ∈ segments, IsForward segment := by
  obtain ⟨segment, member, left, right⟩ := some_crossing chain startLeft finishRight
  have increasing : segment.source < segment.target := by omega
  cases reference : segment.isReference with
  | false => exact ⟨segment, member, reference, increasing⟩
  | true =>
      have consecutive := ((valid segment member).2 reference).1
      have omittedSource := omitted segment member reference
      omega

theorem nonforward_nonnegative (potential : Nat → Int)
    (nondecreasing : ∀ i j, i ≤ j → potential i ≤ potential j)
    (segment : Segment) (valid : Valid potential segment)
    (nonforward : ¬ IsForward segment) :
    0 ≤ gap potential segment := by
  cases reference : segment.isReference with
  | false =>
      have noIncrease : ¬ segment.source < segment.target :=
        fun increase => nonforward ⟨reference, increase⟩
      have potential := nondecreasing segment.target segment.source (by omega)
      have weight := valid.1
      unfold gap
      omega
  | true =>
      have weight := ((valid.2 reference)).2
      unfold gap
      omega

private theorem sum_nonnegative (score : Segment → Int) (segments : List Segment)
    (all : ∀ segment ∈ segments, 0 ≤ score segment) :
    0 ≤ (segments.map score).sum := by
  induction segments with
  | nil => simp
  | cons first rest ih =>
      have firstNonnegative := all first (by simp)
      have restNonnegative := ih (fun segment member => all segment (by simp [member]))
      simp only [List.map_cons, List.sum_cons]
      omega

private theorem sum_positive (score : Segment → Int) (segments : List Segment)
    (all : ∀ segment ∈ segments, 0 ≤ score segment)
    (somePositive : ∃ segment ∈ segments, 0 < score segment) :
    0 < (segments.map score).sum := by
  induction segments with
  | nil => simp at somePositive
  | cons first rest ih =>
      have restAll : ∀ segment ∈ rest, 0 ≤ score segment :=
        fun segment member => all segment (by simp [member])
      obtain ⟨segment, member, positive⟩ := somePositive
      change 0 < score first + (rest.map score).sum
      rcases List.mem_cons.mp member with same | later
      · subst segment
        have restNonnegative := sum_nonnegative score rest restAll
        omega
      · have firstNonnegative := all first (by simp)
        have restPositive := ih restAll ⟨segment, later, positive⟩
        omega

/-- Strict improvement of a competitor forces a strictly improving forward
detour, even when some actual arc costs vanish. -/
theorem strict_competitor_has_strict_detour (potential : Nat → Int)
    (nondecreasing : ∀ i j, i ≤ j → potential i ≤ potential j)
    {start finish : Nat} {segments : List Segment} (chain : Follows start segments finish)
    (valid : ∀ segment ∈ segments, Valid potential segment)
    (shorter : (segments.map Segment.weight).sum < potential finish - potential start) :
    ∃ segment ∈ segments, IsForward segment ∧ gap potential segment < 0 := by
  classical
  by_cases found : ∃ segment ∈ segments, IsForward segment ∧ gap potential segment < 0
  · exact found
  · have all : ∀ segment ∈ segments, 0 ≤ gap potential segment := by
      intro segment member
      by_cases forward : IsForward segment
      · have notNegative : ¬ gap potential segment < 0 :=
          fun negative => found ⟨segment, member, forward, negative⟩
        omega
      · exact nonforward_nonnegative potential nondecreasing segment (valid segment member) forward
    have totalNonnegative := sum_nonnegative (gap potential) segments all
    have total := telescoping potential chain
    omega

/-- A tied or improving competitor that omits a reference arc has a
forward detour whose gap is nonpositive under the same actual weights. -/
theorem weak_competitor_has_weak_detour (potential : Nat → Int)
    (nondecreasing : ∀ i j, i ≤ j → potential i ≤ potential j)
    {start finish cut : Nat} {segments : List Segment} (chain : Follows start segments finish)
    (startLeft : start ≤ cut) (finishRight : cut < finish)
    (valid : ∀ segment ∈ segments, Valid potential segment)
    (omitted : ∀ segment ∈ segments, segment.isReference = true → segment.source ≠ cut)
    (noLonger : (segments.map Segment.weight).sum ≤ potential finish - potential start) :
    ∃ segment ∈ segments, IsForward segment ∧ gap potential segment ≤ 0 := by
  classical
  by_cases found : ∃ segment ∈ segments, IsForward segment ∧ gap potential segment ≤ 0
  · exact found
  · have positiveForward (segment : Segment) (member : segment ∈ segments)
        (forward : IsForward segment) : 0 < gap potential segment := by
      have notNonpositive : ¬ gap potential segment ≤ 0 :=
        fun nonpositive => found ⟨segment, member, forward, nonpositive⟩
      omega
    have all : ∀ segment ∈ segments, 0 ≤ gap potential segment := by
      intro segment member
      by_cases forward : IsForward segment
      · have positive := positiveForward segment member forward
        omega
      · exact nonforward_nonnegative potential nondecreasing segment (valid segment member) forward
    obtain ⟨segment, member, forward⟩ :=
      missing_reference_arc_forces_forward potential chain startLeft finishRight valid omitted
    have totalPositive := sum_positive (gap potential) segments all
      ⟨segment, member, positiveForward segment member forward⟩
    have total := telescoping potential chain
    omega

private theorem follows_append {start middle finish : Nat} {first second : List Segment}
    (left : Follows start first middle) (right : Follows middle second finish) :
    Follows start (first ++ second) finish := by
  induction left with
  | nil => exact right
  | cons _ ih => exact Follows.cons (ih right)

def referenceStep (potential : Nat → Int) (vertex : Nat) : Segment :=
  ⟨vertex, vertex + 1, potential (vertex + 1) - potential vertex, true⟩

def referenceWalk (potential : Nat → Int) (start : Nat) : Nat → List Segment
  | 0 => []
  | steps + 1 => referenceStep potential start :: referenceWalk potential (start + 1) steps

private theorem reference_follows (potential : Nat → Int) (start steps : Nat) :
    Follows start (referenceWalk potential start steps) (start + steps) := by
  induction steps generalizing start with
  | zero => exact Follows.nil _
  | succ steps ih =>
      have endsAt : start + (steps + 1) = start + 1 + steps := by omega
      rw [endsAt]
      exact Follows.cons (segment := referenceStep potential start) (ih (start + 1))

private theorem reference_valid (potential : Nat → Int)
    (nondecreasing : ∀ i j, i ≤ j → potential i ≤ potential j) (start steps : Nat) :
    ∀ segment ∈ referenceWalk potential start steps, Valid potential segment := by
  induction steps generalizing start with
  | zero => simp [referenceWalk]
  | succ steps ih =>
      intro segment member
      simp only [referenceWalk, List.mem_cons] at member
      rcases member with same | later
      · subst segment
        have nonnegative := nondecreasing start (start + 1) (by omega)
        refine ⟨?_, fun _ => ⟨rfl, rfl⟩⟩
        change 0 ≤ potential (start + 1) - potential start
        omega
      · exact ih (start + 1) segment later

private theorem reference_weight (potential : Nat → Int) (start steps : Nat) :
    ((referenceWalk potential start steps).map Segment.weight).sum =
      potential (start + steps) - potential start := by
  induction steps generalizing start with
  | zero => simp [referenceWalk]
  | succ steps ih =>
      simp only [referenceWalk, List.map_cons, List.sum_cons, referenceStep]
      rw [ih (start + 1)]
      have endsAt : start + 1 + steps = start + (steps + 1) := by omega
      rw [endsAt]
      omega

def splice (potential : Nat → Int) (start finish : Nat) (detour : Segment) : List Segment :=
  referenceWalk potential start (detour.source - start) ++
    (detour :: referenceWalk potential detour.target (finish - detour.target))

/-- Keeping the reference segments before and after a legal detour produces
a competing trace with exactly that detour's gap. -/
theorem splice_preserves_gap (potential : Nat → Int)
    (nondecreasing : ∀ i j, i ≤ j → potential i ≤ potential j)
    {start finish : Nat} {detour : Segment} (left : start ≤ detour.source)
    (right : detour.target ≤ finish) (valid : Valid potential detour) :
    Follows start (splice potential start finish detour) finish ∧
      detour ∈ splice potential start finish detour ∧
      (∀ segment ∈ splice potential start finish detour, Valid potential segment) ∧
      ((splice potential start finish detour).map Segment.weight).sum -
        (potential finish - potential start) = gap potential detour := by
  have leftEnd : start + (detour.source - start) = detour.source := by omega
  have rightEnd : detour.target + (finish - detour.target) = finish := by omega
  have leftTrace := reference_follows potential start (detour.source - start)
  have rightTrace := reference_follows potential detour.target (finish - detour.target)
  rw [leftEnd] at leftTrace
  rw [rightEnd] at rightTrace
  refine ⟨follows_append leftTrace (Follows.cons rightTrace), by simp [splice], ?_, ?_⟩
  · intro segment member
    simp only [splice, List.mem_append, List.mem_cons] at member
    rcases member with before | same | after
    · exact reference_valid potential nondecreasing start _ segment before
    · exact same ▸ valid
    · exact reference_valid potential nondecreasing detour.target _ segment after
  · simp only [splice, List.map_append, List.sum_append, List.map_cons, List.sum_cons,
      reference_weight, leftEnd, rightEnd, gap]
    omega

#print axioms telescoping
#print axioms missing_reference_arc_forces_forward
#print axioms strict_competitor_has_strict_detour
#print axioms weak_competitor_has_weak_detour
#print axioms splice_preserves_gap

end ShortestPath.ForwardDetour
