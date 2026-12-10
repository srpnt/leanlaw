"""Hrvatski zakoni u Leanu: what was found. Square, site palette, Croatian.

Render (draft):  $MANIM -r 540,540 --frame_rate 15 script.py S1Dots S2Ref S3Ref2025 S4Date S5Deadline S6Proof
Every number and quotation comes from the repository (lean/results, site.json) or the gazette text.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from manim import *

config.frame_width = 8
config.frame_height = 8
config.background_color = "#f7f5f0"

HERE = Path(__file__).parent
PAPER, PAPER2 = "#f7f5f0", "#efece5"
INK, INK2, MUTE = "#191a1d", "#3d4047", "#6a6e77"
RULE, SAND = "#dcd8cf", "#d8d1c3"
ACC, ACC_T = "#b3122b", "#f6dfe3"
SERIF, SANS, MONO = "Source Serif 4", "Inter", "Menlo"
import os
LANGV = os.environ.get("VLANG", "hr")


def L(hr, en):
    """Caption language. The quoted official text stays in Croatian in both versions."""
    return en if LANGV == "en" else hr


# ------------------------------------------------------------------ text helpers
K = 4  # Pango spaces glyphs badly at small sizes: render large, scale down


def T(s, size=22, color=INK, font=SANS, weight=NORMAL, **kw):
    return Text(s, font=font, font_size=size * K, color=color, weight=weight, **kw).scale(1 / K)


def caption(label, head, sub=None):
    """US-style lower block: small label, serif headline, optional sans subline. Anchored bottom-left."""
    # `label` kept in the signature for reference; not drawn (Ivan: redundant, takes space)
    h = T(head, 34, INK, SERIF, weight=SEMIBOLD)
    if h.width > 7.1:
        h.scale_to_fit_width(7.1)
    g = VGroup(h)
    if sub:
        s = T(sub, 19, INK2, SANS)
        if s.width > 7.1:
            s.scale_to_fit_width(7.1)
        g.add(s)
    g.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
    g.to_corner(DL, buff=0.45)
    rule = Line(LEFT * 3.55, RIGHT * 3.55, stroke_width=1, color=RULE).next_to(g, UP, buff=0.28)
    rule.align_to(g, LEFT)
    return VGroup(rule, g)


def excerpt(lines, hl, size=24, width=7.1):
    """Quoted official text. `lines`: list of strings; `hl`: (line_index, substring) to highlight."""
    rows = VGroup()
    for i, ln in enumerate(lines):
        t2c = {hl[1]: ACC} if i == hl[0] else {}
        rows.add(Text(ln, font=SERIF, font_size=size * K, color=INK2, t2c=t2c).scale(1 / K))
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.17)
    if rows.width > width:
        rows.scale_to_fit_width(width)
    # highlight box behind the red glyphs
    line = rows[hl[0]]
    glyphs = VGroup(*[g for g in line.submobjects if g.get_fill_color().to_hex().lower() == ACC.lower()])
    box = BackgroundRectangle(glyphs, color=ACC_T, fill_opacity=1, buff=0.05)
    box.stretch(1.25, 1)
    box.set_z_index(-1)
    for i, r in enumerate(rows):
        if i != hl[0]:
            r.set_opacity(0.55)
    return VGroup(box, rows), box, glyphs


def source_tag(s):
    return T(s, 14, MUTE, MONO)


def hold(scene, t):
    scene.wait(t)


# ------------------------------------------------------------------ 1. dots
def dots_image(path, px=1800):
    d = json.loads((HERE / "dots.json").read_text())
    n, flagged, red = d["n"], set(d["flagged"]), set(d["red"])
    cols = 280
    rows = -(-n // cols)
    cell = px / cols
    img = np.zeros((int(rows * cell) + 2, px, 4), dtype=np.uint8)

    def rgba(h, a=255):
        h = h.lstrip("#")
        return [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [a]
    ink, sand = rgba("#3d4047", 200), rgba("#b8862b", 255)
    r = max(1, int(cell * 0.34))
    for i in range(n):
        y, x = divmod(i, cols)
        cx, cy = int(x * cell + cell / 2), int(y * cell + cell / 2)
        col = sand if i in flagged else ink
        img[cy - r:cy + r, cx - r:cx + r] = col
    Image.fromarray(img, "RGBA").save(path)
    # second layer: only the 1,442 Lean could not resolve, larger
    ov = np.zeros_like(img)
    r2 = max(2, int(cell * 0.48))
    for i in flagged:
        y, x = divmod(i, cols)
        cx, cy = int(x * cell + cell / 2), int(y * cell + cell / 2)
        ov[cy - r2:cy + r2, cx - r2:cx + r2] = sand
    Image.fromarray(ov, "RGBA").save(str(path).replace(".png", "-flagged.png"))
    return cols, rows, cell, sorted(red)


class S1Dots(Scene):
    def construct(self):
        p = HERE / "assets" / "dots.png"
        p.parent.mkdir(exist_ok=True)
        cols, rows, cell, red = dots_image(p)
        im = ImageMobject(str(p))
        im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        im.scale_to_fit_width(7.1).to_edge(UP, buff=0.55)
        fl = ImageMobject(str(p).replace(".png", "-flagged.png"))
        fl.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        fl.scale_to_fit_width(7.1).move_to(im)
        W, H = im.width, im.height
        ox, oy = im.get_left()[0], im.get_top()[1]
        k = W / cols

        def pos(i):
            y, x = divmod(i, cols)
            return np.array([ox + (x + 0.5) * k, oy - (y + 0.5) * k, 0])

        reds = VGroup(*[Dot(pos(i), radius=0.045, color=ACC) for i in red])
        rings = VGroup(*[Circle(radius=0.12, color=ACC, stroke_width=1.6).move_to(pos(i)) for i in red])

        cap1 = caption("Lean · provjera upućivanja u Narodnim novinama",
                       L("56.840 upućivanja unutar hrvatskih zakona.", "56,840 references inside Croatian laws."),
                       L("Svaka točka je jedno upućivanje na članak i stavak.", "Each dot is one reference to an article and paragraph."))
        self.play(FadeIn(im, run_time=1.6), FadeIn(cap1, shift=UP * 0.1, run_time=1.0))
        hold(self, 1.6)
        cap2 = caption("Lean · provjera upućivanja u Narodnim novinama",
                       L("1.442 Lean nije mogao razriješiti.", "Lean could not resolve 1,442."),
                       L("Većinom stariji zakoni u kojima stavci nisu označeni.", "Mostly older laws whose paragraphs carry no numbers."))
        self.play(FadeOut(cap1, run_time=0.35))
        self.play(FadeIn(cap2, run_time=0.45), im.animate.set_opacity(0.4), FadeIn(fl), run_time=0.8)
        hold(self, 2.2)
        cap3 = caption("Lean · provjera upućivanja u Narodnim novinama",
                       L("15 vodi na stavak koji ne postoji.", "15 lead to a paragraph that does not exist."),
                       L("Otprilike jedno na svakih 3.800.", "Roughly one in every 3,800."))
        self.play(FadeOut(cap2, run_time=0.35))
        self.play(im.animate.set_opacity(0.25), fl.animate.set_opacity(0.25), FadeIn(cap3), run_time=0.7)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in reds], lag_ratio=0.08, run_time=1.4),
                  LaggedStart(*[Create(c) for c in rings], lag_ratio=0.08, run_time=1.4))
        hold(self, 2.4)
        self.play(FadeOut(Group(im, fl, reds, rings, cap3)), run_time=0.6)


# ------------------------------------------------------------------ article stack rig
def stack(n_have, cited, x0=0, y_top=2.2, bar_w=2.6, gap=0.012, total_h=3.0, label=None, show_nums=(1,)):
    """Article as a column of its numbered paragraphs, plus dashed empty slots up to the cited one."""
    slots = max(n_have, cited)
    h = min(0.16, (total_h - gap * slots) / slots)
    g = VGroup()
    bars = VGroup()
    for i in range(1, slots + 1):
        y = y_top - (i - 1) * (h + gap)
        r = Rectangle(width=bar_w, height=h, stroke_width=0)
        r.move_to([x0, y - h / 2, 0])
        if i <= n_have:
            r.set_fill(SAND if i != cited else INK2, 1)
        else:
            r = DashedVMobject(Rectangle(width=bar_w, height=h, color=ACC if i == cited else MUTE,
                                         stroke_width=1.4 if i == cited else 0.8), num_dashes=28)
            r.move_to([x0, y - h / 2, 0])
            if i != cited:
                r.set_opacity(0.45)
        bars.add(r)
    g.add(bars)
    nums = VGroup()
    for i in sorted(set(show_nums) | {n_have, cited}):
        t = T(L(f"st. {i}.", f"para. {i}"), 14, ACC if i == cited else MUTE, MONO)
        t.next_to(bars[i - 1], LEFT, buff=0.12)
        nums.add(t)
    g.add(nums)
    if label:
        lab = T(label, 17, INK, SANS, weight=SEMIBOLD).next_to(bars, UP, buff=0.32)
        g.add(lab)
    return g, bars, nums


class S2Ref(Scene):
    def construct(self):
        ex, box, glyphs = excerpt([
            "– pravila o nefrekvencijskim pomoćnim",
            "uslugama za distribucijski sustav iz",
            "članka 52. stavka 29. ovoga Zakona",
            "– pravila o upravljanju zagušenjima u",
            "distribucijskom sustavu iz članka 52.",
            "stavka 38. ovoga Zakona",
            "– pravila primjene nadomjesnih krivulja",
        ], (5, "stavka 38."))
        ex.to_edge(LEFT, buff=0.45).set_y(1.35)
        tag = source_tag(L("NN 111/2021 · Zakon o tržištu el. energije · čl. 112. st. 1.", "NN 111/2021 · Electricity Market Act · Art. 112(1)"))
        tag.next_to(ex, UP, buff=0.18, aligned_edge=LEFT)
        cap = caption("Upućivanje · dokazano u Leanu",
                      L("Upućuje na stavak 38. Članak 52. ima 35 stavaka.", "It cites paragraph 38. Article 52 has 35 paragraphs."),
                      L("Izmjenom iz 2026. dodan je stavak 36. Stavka 38. ni danas nema.", "Paragraph 36 was added in 2026. There is still no 38."))
        self.play(FadeIn(tag), FadeIn(ex[1], shift=UP * 0.08), run_time=1.0)
        self.play(FadeIn(box), run_time=0.5)
        hold(self, 1.4)
        # replace the text with article 52, paragraph by paragraph
        art, bars, nums = stack(35, 38, x0=0.35, y_top=2.75, bar_w=3.6, total_h=4.0, label=L("Članak 52.", "Article 52"),
                                show_nums=(1,))
        miss = T(L("ne postoji", "does not exist"), 15, ACC, SANS, weight=SEMIBOLD).next_to(bars[37], RIGHT, buff=0.2)
        self.play(FadeOut(ex), FadeOut(tag), run_time=0.5)
        self.play(FadeIn(art[2]), LaggedStart(*[FadeIn(b) for b in bars[:35]], lag_ratio=0.02, run_time=1.2),
                  FadeIn(cap, shift=UP * 0.1, run_time=1.0))
        self.play(FadeIn(nums), LaggedStart(*[Create(b) for b in bars[35:]], lag_ratio=0.3, run_time=1.0))
        self.play(FadeIn(miss, shift=LEFT * 0.08), run_time=0.5)
        hold(self, 3.2)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


class S3Ref2025(Scene):
    def construct(self):
        a, ba, na = stack(7, 8, x0=-1.45, y_top=2.5, bar_w=2.0, total_h=2.4, label=L("Članak 51.", "Article 51"), show_nums=(1,))
        b, bb, nb = stack(10, 11, x0=2.35, y_top=2.5, bar_w=2.0, total_h=2.4, label=L("Članak 100.", "Article 100"), show_nums=(1,))
        def lab(title, nn, ref):
            g = VGroup(T(title, 16, INK2, SANS, weight=SEMIBOLD), source_tag(nn), source_tag(ref)).arrange(DOWN, buff=0.08)
            return g
        ta = lab(L("Energetska učinkovitost", "Energy Efficiency Act"), "NN 155/2025", L("čl. 58. st. 3. → čl. 51. st. 8.", "Art. 58(3) → Art. 51(8)"))
        tb = lab(L("Klimatske promjene", "Climate Change Act"), "NN 67/2025", L("čl. 94. st. 8. → čl. 100. st. 11.", "Art. 94(8) → Art. 100(11)"))
        ta.next_to(ba, DOWN, buff=0.35).set_x(-1.75)
        tb.next_to(bb, DOWN, buff=0.35).set_x(2.05)
        cap = caption("Upućivanje · dokazano u Leanu",
                      L("Ista pogreška i u zakonima iz 2025.", "The same error in laws from 2025."),
                      L("Stavak odmah iza posljednjeg: članak ima jedan stavak manje.", "One paragraph past the last: the article is one short."))
        self.play(FadeIn(cap, shift=UP * 0.1),
                  LaggedStart(*[FadeIn(x) for x in ba[:7]], lag_ratio=0.05),
                  LaggedStart(*[FadeIn(x) for x in bb[:10]], lag_ratio=0.04),
                  FadeIn(a[2]), FadeIn(b[2]), run_time=1.2)
        self.play(Create(ba[7]), Create(bb[10]), FadeIn(na), FadeIn(nb), FadeIn(ta), FadeIn(tb), run_time=0.9)
        hold(self, 3.4)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ------------------------------------------------------------------ 3. calendar
class S4Date(Scene):
    def construct(self):
        ex, box, glyphs = excerpt([
            "– na ročištu održanom 30. studenoga",
            "1999. sud je saslušao svjedoka;",
            "– na ročištu održanom 38. siječnja 2000.",
            "glavna rasprava je odgođena zbog",
            "nepristupa vještaka;",
            "– dana 3. ožujka 2000. održan je očevid",
        ], (2, "38. siječnja 2000."))
        ex.to_edge(LEFT, buff=0.45).set_y(1.35)
        tag = source_tag(L("NN 9/2007 · Odluka Ustavnog suda U-IIIA-5029/2005", "NN 9/2007 · Constitutional Court decision U-IIIA-5029/2005"))
        tag.next_to(ex, UP, buff=0.18, aligned_edge=LEFT)
        cap = caption("Datum · kalendar dokazan u Leanu",
                      L("Ročište održano 38. siječnja 2000.", "A hearing held on 38 January 2000."),
                      L("37 nemogućih datuma u službenom dijelu. Nijedan u zakonu.", "37 impossible dates in the official gazette. None in a law."))
        self.play(FadeIn(tag), FadeIn(ex[1], shift=UP * 0.08), run_time=1.0)
        self.play(FadeIn(box), run_time=0.5)
        hold(self, 1.3)
        self.play(FadeOut(ex), FadeOut(tag), run_time=0.5)

        # January 2000: 1 Jan was a Saturday (Monday-first grid, offset 5)
        c, w = 0.7, 0.62
        heads = VGroup(*[T(d, 14, MUTE, SANS) for d in L(["pon", "uto", "sri", "čet", "pet", "sub", "ned"], ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])])
        cells = VGroup()
        x0, y0 = -3 * c, 2.2
        for i, d in enumerate(heads):
            d.move_to([x0 + i * c, y0 + 0.45, 0])
        month = T(L("Siječanj 2000.", "January 2000"), 20, INK, SERIF, weight=SEMIBOLD).move_to([0, y0 + 0.95, 0])
        for day in range(1, 39):
            k = day - 1 + 5
            row, col = divmod(k, 7)
            p = np.array([x0 + col * c, y0 - row * c * 0.86, 0])
            if day <= 31:
                sq = Square(w, stroke_width=0, fill_color=PAPER2, fill_opacity=1).move_to(p)
                n = T(str(day), 17, INK2, SANS).move_to(p)
            else:
                col_ = ACC if day == 38 else MUTE
                sq = DashedVMobject(Square(w, color=col_, stroke_width=1.6 if day == 38 else 0.8), num_dashes=16).move_to(p)
                if day != 38:
                    sq.set_opacity(0.5)
                n = T(str(day), 17, col_, SANS, weight=SEMIBOLD if day == 38 else NORMAL).move_to(p)
                if day != 38:
                    n.set_opacity(0.5)
            cells.add(VGroup(sq, n))
        self.play(FadeIn(month), FadeIn(heads), LaggedStart(*[FadeIn(x) for x in cells[:31]], lag_ratio=0.02),
                  FadeIn(cap, shift=UP * 0.1), run_time=1.3)
        self.play(LaggedStart(*[FadeIn(x) for x in cells[31:]], lag_ratio=0.18), run_time=1.2)
        self.play(Indicate(cells[37], color=ACC, scale_factor=1.15), run_time=0.8)
        hold(self, 2.6)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ------------------------------------------------------------------ 4. deadline
class S5Deadline(Scene):
    def construct(self):
        ex, box, glyphs = excerpt([
            "(3) Prijedlog pravilnika iz članka 19.",
            "stavka 5. ovoga Zakona, Odbor za standarde",
            "financijskog izvještavanja dužan je",
            "dostaviti ministru financija",
            "najkasnije do 1. srpnja 2015.",
        ], (4, "najkasnije do 1. srpnja 2015."))
        ex.to_edge(LEFT, buff=0.45).set_y(1.35)
        tag = source_tag(L("NN 78/2015 · Zakon o računovodstvu · čl. 44. st. 3.", "NN 78/2015 · Accounting Act · Art. 44(3)"))
        tag.next_to(ex, UP, buff=0.18, aligned_edge=LEFT)
        cap = caption("Rok · datumi dokazani u Leanu, obveza potvrđena čitanjem",
                      L("Sabor je 3. srpnja izglasao rok od 1. srpnja.", "On 3 July, Parliament passed a 1 July deadline."),
                      L("Zakon je objavljen 17. srpnja 2015. Tri takva roka u zakonima.", "Published 17 July 2015. Three such deadlines in laws."))
        self.play(FadeIn(tag), FadeIn(ex[1], shift=UP * 0.08), run_time=1.0)
        self.play(FadeIn(box), run_time=0.5)
        hold(self, 1.4)
        self.play(FadeOut(ex), FadeOut(tag), run_time=0.5)

        # timeline 25 June – 20 July 2015 (day index: 1 July = 31)
        start, end = 25, 50
        X0, X1, Y = -3.3, 3.3, 0.7
        def x(d):
            return X0 + (d - start) / (end - start) * (X1 - X0)
        axis = Line([X0, Y, 0], [X1, Y, 0], color=RULE, stroke_width=2)
        ticks = VGroup()
        for d, lab in [(25, L("25. 6.", "25 Jun")), (31, L("1. 7.", "1 Jul")), (40, L("10. 7.", "10 Jul")), (50, L("20. 7.", "20 Jul"))]:
            ticks.add(Line([x(d), Y - 0.06, 0], [x(d), Y + 0.06, 0], color=MUTE, stroke_width=1.2),
                      T(lab, 14, MUTE, MONO).move_to([x(d), Y - 0.32, 0]))
        def event(d, top, date, color, side=UP, dy=0.3):
            dot = Dot([x(d), Y, 0], radius=0.09, color=color)
            t = VGroup(T(top, 16, color, SANS, weight=SEMIBOLD), T(date, 19, color, SERIF)).arrange(DOWN, buff=0.07)
            t.next_to(dot, side, buff=dy)
            return dot, t
        d1, t1 = event(31, L("rok", "deadline"), L("1. srpnja", "1 July"), ACC)
        d2, t2 = event(33, L("Sabor donosi zakon", "Parliament adopts the law"), L("3. srpnja", "3 July"), INK, side=UP, dy=1.25)
        d3, t3 = event(47, L("objava", "published"), L("17. srpnja", "17 July"), INK)
        lead = Line(d2.get_center() + UP * 0.1, t2.get_bottom() + DOWN * 0.05, color=RULE, stroke_width=1)
        t1.shift(LEFT * 0.3)
        t2.shift(RIGHT * 0.6)
        self.play(Create(axis), FadeIn(ticks), FadeIn(cap, shift=UP * 0.1), run_time=0.9)
        self.play(GrowFromCenter(d1), FadeIn(t1, shift=DOWN * 0.08), run_time=0.7)
        self.play(GrowFromCenter(d2), Create(lead), FadeIn(t2, shift=DOWN * 0.08), run_time=0.8)
        self.play(GrowFromCenter(d3), FadeIn(t3, shift=DOWN * 0.08), run_time=0.7)
        hold(self, 3.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ------------------------------------------------------------------ 5. proof
class S6Proof(Scene):
    def construct(self):
        # verbatim from lean/CroatianLaw/K/Check (theorem for the electricity-market act, NN 111/2021)
        code = VGroup(
            T("theorem e0196_0 :", 16, INK2, MONO),
            T("let refs : List Ref := [ …, ⟨21126, 11200, 1, 5200, 38⟩, … ]", 16, INK2, MONO),
            T("sourcesIndexed e0196 refs = true ∧", 16, INK2, MONO),
            T("faults e0196 refs = [(21126, .noParagraph)] := by", 16, INK2, MONO, t2c={"(21126, .noParagraph)": ACC}),
            T("decide +kernel", 16, ACC, MONO),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.13)
        for line in code[1:]:
            line.shift(RIGHT * 0.32)  # Text drops leading spaces; indent by hand
        note = T(L("Zakon o tržištu el. energije: jedina pogreška je čl. 52. st. 38.", "Electricity Market Act: the only error is Art. 52(38)."), 15, MUTE, SANS)
        code.scale_to_fit_width(6.5)
        card = SurroundingRectangle(code, color=RULE, fill_color="#ffffff", fill_opacity=1, stroke_width=1, buff=0.25,
                                    corner_radius=0.04)
        g = VGroup(card, code).move_to(UP * 1.5)
        cap = caption("Dokaz",
                      L("789 teorema. Jezgra Leana provjerava svaki.", "789 theorems. Lean's kernel checks every one."),
                      L("Bez aksioma. Kad se izmijeni i jedan podatak, provjera ne prolazi.", "No axioms. Change a single fact and the check fails."))
        foot = T(L("Nalazi koji ovise o čitanju prvo su čitanje, ne pravno mišljenje.", "Findings that depend on reading are a first reading, not a legal opinion."), 15, MUTE, SANS)
        note.next_to(card, UP, buff=0.2).align_to(card, LEFT)
        foot.next_to(card, DOWN, buff=0.35).align_to(card, LEFT)
        self.play(FadeIn(card), LaggedStart(*[FadeIn(l, shift=RIGHT * 0.05) for l in code], lag_ratio=0.3),
                  FadeIn(cap, shift=UP * 0.1), run_time=1.6)
        self.play(FadeIn(note), FadeIn(foot), run_time=0.6)
        hold(self, 3.4)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
