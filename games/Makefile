
DIRS := \
	alpharay \
	bards_tale_iii_d82/src \
	dragon_wars/src \
	dragon_wars_d82/src \
	giana_sisters \
	lemmings \
	petsrescue \
	prince_of_persia \
	turbo_outrun \


.PHONY: all clean $(DIRS)

all: $(DIRS)

$(DIRS):
	$(MAKE) -C $@

clean:
	@for dir in $(DIRS); do \
	    $(MAKE) -C $$dir clean; \
	done
