with open("js/features-farmer.js", "r", encoding="utf-8") as f:
    c = f.read()

c = c.replace('<b id="cmCoveredCount">84</b>', '<b id="cmCoveredCount">90+</b>')
c = c.replace('if (countEl && res.data.crops_covered) countEl.textContent = res.data.crops_covered;', 'if (countEl && res.data.crops_covered) countEl.textContent = res.data.crops_covered + "+";')

with open("js/features-farmer.js", "w", encoding="utf-8") as f:
    f.write(c)

print("Updated features-farmer.js cmCoveredCount successfully!")
