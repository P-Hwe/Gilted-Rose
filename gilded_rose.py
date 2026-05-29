class GildedRose(object):
    def __init__(self, items):
        self.items = items

    def update_quality(self):
        for item in self.items:
            self._update_item(item)

    def _update_item(self, item):
        if item.name == "Sulfuras, Hand of Ragnaros":
            return

        self._update_sell_in(item)

        if item.name == "Aged Brie":
            self._increase_quality(item, 1 if item.sell_in >= 0 else 2)

        elif item.name == "Backstage passes to a TAFKAL80ETC concert":
            self._update_backstage_pass(item)

        elif item.name.startswith("Conjured"):
            self._decrease_quality(item, 2 if item.sell_in >= 0 else 4)

        else:
            self._decrease_quality(item, 1 if item.sell_in >= 0 else 2)

    def _update_sell_in(self, item):
        item.sell_in -= 1

    def _update_backstage_pass(self, item):
        if item.sell_in < 0:
            item.quality = 0
            return

        if item.sell_in < 5:
            self._increase_quality(item, 3)
        elif item.sell_in < 10:
            self._increase_quality(item, 2)
        else:
            self._increase_quality(item, 1)

    def _increase_quality(self, item, amount):
        item.quality = min(50, item.quality + amount)

    def _decrease_quality(self, item, amount):
        item.quality = max(0, item.quality - amount)


class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)
