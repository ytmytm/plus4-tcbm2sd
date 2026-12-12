
DIRS := \
	alpharay \
	bards_tale_tcbm \
	bards_tale_iii_d82/src \
	battle_chess \
	dragon_wars/src \
	dragon_wars_d82/src \
	giana_sisters \
	gnome_ranger \
	goonies \
	grand_prix_circuit \
	ingrids_back \
	lands_of_zador \
	laser_squad_ii \
	lemmings \
	myth \
	petsrescue \
	prince_of_persia \
	spy_collection \
	tass_times_in_tonetown \
	turbo_outrun \


.PHONY: all clean $(DIRS)

all: $(DIRS)

$(DIRS):
	$(MAKE) -C $@

clean:
	@for dir in $(DIRS); do \
	    $(MAKE) -C $$dir clean; \
	done
