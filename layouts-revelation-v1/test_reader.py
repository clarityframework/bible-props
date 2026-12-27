import ast
import json
import math
import unittest
from collections import Counter

from reader import ROOT, ground, load, read


class Views(unittest.TestCase):
    def test_all(self):
        data = load()
        self.assertEqual((data["unit"], data["up"], data["floor"]), ("m", "Z", 0))
        self.assertEqual(len(data["scenes"]), 12)
        styles = Counter()
        ids = set()
        for s in data["scenes"]:
            self.assertEqual(len(s["references"]), 2)
            self.assertEqual(len(s["views"]), 5)
            self.assertTrue(s["reason"] and s["intent"])
            for i, d in enumerate(s["views"], 1):
                self.assertEqual(d, read(s["key"], i))
                self.assertNotIn(d["id"], ids)
                ids.add(d["id"])
                c, l, m = d["camera"], d["light"], d["measured"]
                styles[c["level"], c["lens_mm"], l["label"]] += 1
                self.assertEqual(c["eye"][2], c["eye_height_m"])
                self.assertEqual(l["position"][2], l["height_m"])
                for source, target, direction in [(c["eye"], c["look"], c["direction"]),
                                                   (l["position"], l["aim"], l["direction"])]:
                    length = math.dist(source, target)
                    self.assertGreater(length, 0)
                    for a, b, v in zip(source, target, direction, strict=True):
                        self.assertAlmostEqual((b-a)/length, v, delta=.00001)
                self.assertAlmostEqual(l["key_fill_ratio"], sum(l["rgb"])/sum(l["fill"]), delta=.002)
                self.assertTrue(d["motion_5s"] and d["shadow_casters"])
                self.assertEqual(set(o["layer"] for o in d["objects"]), {"前景", "中景", "後景"})
                self.assertTrue(0 < m["foreground"] <= 1/3 and m["subject"] > 0)
                self.assertTrue(all(0 <= v <= 1 for v in m["screen_center"]))
                x, y, w, h = d["quiet_rect_xywh"]
                self.assertTrue(min(x, y) >= 0 and x+w <= 1 and y+h <= 1)
                self.assertAlmostEqual(w*h, .25)
                by_id = {o["id"]: o for o in d["objects"]}
                self.assertEqual(len(by_id), len(d["objects"]))
                self.assertEqual(by_id[d["subject"]]["role"], "主役")
                self.assertTrue(set(d["shadow_casters"]) <= set(by_id))
                self.assertEqual(d["crossings"], [])
                for o in d["objects"]:
                    self.assertTrue(o["kind"] and o["role"] and o["source"])
                    self.assertEqual(len(o["at"]), 3)
                    self.assertGreater(min(o["size_m"]), 0)
                    self.assertTrue(math.isfinite(o["yaw_deg"]))
                    if "pose" in o:
                        self.assertGreater(o["height_m"], 0)
        self.assertEqual(len(ids), 60)
        self.assertLessEqual(max(styles.values()), 3)

    def test_cards(self):
        for s in load()["scenes"]:
            card = json.loads((ROOT / (s["key"]+".part.json")).read_text(encoding="utf8"))
            call = ast.parse(card["call"], mode="eval").body
            self.assertEqual((card["module"], call.func.id), ("reader.py", "read"))
            d = read(*map(ast.literal_eval, call.args))
            self.assertEqual(d, read(s["key"], s["pick"]))
            cam = d["camera"]
            view, = card["views"]
            self.assertEqual([cam["eye"], cam["look"], cam["lens_mm"]],
                             [view["eye"], view["look"], view["lens"]])
            if d["measured"]["clear_view_m"] is not None:
                self.assertGreater(d["measured"]["clear_view_m"], .22)
            self.assertEqual(card["size_m"], d["measured"]["extent_m"])
            floor = next(o for o in d["objects"] if o["role"] == "支持面")
            for x, y, yaw in card["stand"]:
                for a in (-.13, .13):
                    for b in (-.11, .11):
                        u, v = x+a, y+b
                        self.assertLess(abs(u-floor["at"][0]), floor["size_m"][0]/2)
                        self.assertLess(abs(v-floor["at"][1]), floor["size_m"][1]/2)
                        z = ground(u, v)
                        self.assertLess(abs(z-floor["at"][2]-floor["size_m"][2]), .01)
                        for o in d["objects"]:
                            if o is floor or o["at"][2] > z+1.7:
                                continue
                            if o["source"] == "hills":
                                self.assertLess(v, o["at"][1]-o["size_m"][1]/2)
                            else:
                                t = math.radians(o["yaw_deg"])
                                xx, yy = u-o["at"][0], v-o["at"][1]
                                dx = xx*math.cos(t)+yy*math.sin(t)
                                dy = -xx*math.sin(t)+yy*math.cos(t)
                                scale = 1 if "pose" in o else .5
                                self.assertTrue(abs(dx)>o["size_m"][0]*scale or abs(dy)>o["size_m"][1]*scale)

    def test_counts_and_spacing(self):
        # Perspective projection onto the 320 by 180 viewing size.
        def screen(cam, item):
            vx, vy, vz = cam["direction"]
            length = math.hypot(vx, vy)
            right = (vy/length, -vx/length, 0)
            up = (-vx*vz/length, -vy*vz/length, length)
            dx = [a-b for a, b in zip(item["at"], cam["eye"])]
            dx[2] += item["size_m"][2] * .6

            def dot(axis):
                return sum(a*b for a, b in zip(axis, dx))

            z = dot(cam["direction"])
            self.assertGreater(z, 0)
            scale = 320 * cam["lens_mm"] / (36*z)
            return 160+dot(right)*scale, 90-dot(up)*scale

        for key, kind, count in [
            ("isle02", "灯の先", 7), ("isle03", "遠い町", 7),
            ("isle06", "遠くを行く人", 4), ("isle07", "遠くを行く人", 64),
        ]:
            for i in range(1, 6):
                d = read(key, i)
                self.assertEqual(sum(o["kind"] == kind for o in d["objects"]), count)
                if key == "isle02":
                    self.assertEqual(len(d["light"]["lamps"]), 7)
            if key == "isle07":  # Successive rows overlap in the crowd.
                continue
            pick = read(key)
            pts = []
            for o in pick["objects"]:
                if o["kind"] != kind:
                    continue
                p = screen(pick["camera"], o)
                self.assertTrue(0 < p[0] < 320 and 0 < p[1] < 180)
                for q in pts:
                    self.assertGreater(math.dist(p, q), 24)
                pts.append(p)
        for i in range(1, 6):
            d = read("isle04", i)
            self.assertTrue(set(d["shadow_subject"]) <= set(d["shadow_casters"]))
            self.assertLess(d["measured"]["subject"], d["measured"]["wall"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            read(variant=0)
        with self.assertRaises(KeyError):
            read("missing")


if __name__ == "__main__":
    unittest.main()
