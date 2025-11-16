import pygame; 
import vector as v; 
import random;
import math; 

# responsible for controlling all logic in the simulation 
class Director(): 
    # IN: width [int], height [int], chunksize [int] 
    def __init__(self, width, height, chunksize): 
        self.__id = 0; 
        self.__prey           = self.__Make2DArray(width, height, chunksize);  
        self.__predators      = self.__Make2DArray(width, height, chunksize);  
        self.__newprey        = []; 
        self.__newpredators   = []; 
        self.__prey_img       = pygame.image.load('prey.png'); 
        self.__prey_img       = pygame.transform.scale(self.__prey_img,(16, 16)); 
        self.__predator_img   = pygame.image.load('predator.png'); 
        self.__predator_img   = pygame.transform.scale(self.__predator_img,(16, 16)); 
        self.__width          = width; 
        self.__height         = height; 
        self.__chunksize      = chunksize; 

    # create prey-object 
    # IN: amount [int], 
    # startHunger [float], hungerRate [float], offspringCost [float], 
    # movementSpeed [float], maxVel [float], maxAcc [float], 
    # visionRadius [float] 
    def CreatePrey(self, amount, startHunger, hungerRate, offspringCost, movementSpeed, maxVel, maxAcc, visionRadius): 
        i = 0; 
        for i in range(amount): 
            # random position 
            posX = random.randrange(0, self.__width); 
            posY = random.randrange(0, self.__height); 
            chunkPos = self.__CalculateChunkPosition(posX, posY); 

            # create object 
            prey = Prey(
                "a" + str(self.__id),                                                                         # initialisation 
                startHunger, hungerRate, offspringCost,                                                     # hunger 
                movementSpeed, maxVel, maxAcc, posX, posY, random.uniform(-1, 1), random.uniform(-1, 1),    # movement 
                visionRadius,                                                                               # vision 
                self
            )
            self.__prey[chunkPos[0]][chunkPos[1]].append(prey); # append to correct chunk 
            self.__id += 1; # internal id 

    # create predator-object 
    # IN: amount [int], 
    # startHunger [float], hungerRate [float], offspringCost [float], 
    # movementSpeed [float], maxVel [float], maxAcc [float], 
    # visionRadius [float] 
    def CreatePredator(self, amount, startHunger, hungerRate, offspringCost, movementSpeed, maxVel, maxAcc, visionRadius): 
        i = 0; 
        for i in range(amount): 
            # random position 
            posX = random.randrange(0, self.__width); 
            posY = random.randrange(0, self.__height); 
            chunkPos = self.__CalculateChunkPosition(posX, posY); 

            # create object 
            predator = Predator(
                "b" + str(self.__id),                                                                         # initialisation 
                startHunger, hungerRate, offspringCost,                                                     # hunger 
                movementSpeed, maxVel, maxAcc, posX, posY, random.uniform(-1, 1), random.uniform(-1, 1),    # movement 
                visionRadius,                                                                               # vision 
                self
            )
            self.__predators[chunkPos[0]][chunkPos[1]].append(predator); # append to correct chunk 
            self.__id += 1; # internal id 

    # handles all updating logic 
    def Update(self): 
        # create new arrays 
        self.__newprey      = self.__Make2DArray(self.__width, self.__height, self.__chunksize); 
        self.__newpredators = self.__Make2DArray(self.__width, self.__height, self.__chunksize); 

        # prey update 
        for row in self.__prey: 
            for chunk in row: 
                for prey in chunk: 
                    if prey.GetAlive() == False: # stop if animal is dead 
                        continue; 
                    self.__AnimalUpdate(prey); # animal logic 
                    # append to new array in correct chunk 
                    chunkPos = self.__CalculateChunkPosition(prey.GetPos().getX(), prey.GetPos().getY()); 
                    self.__newprey[chunkPos[0]][chunkPos[1]].append(prey); 

        # predator update 
        for row in self.__predators: 
            for chunk in row: 
                for predator in chunk: 
                    if predator.GetAlive() == False: # stop if animal is dead 
                        continue; 
                    self.__AnimalUpdate(predator); # animal logic  
                    # append to new array in correct chunk 
                    chunkPos = self.__CalculateChunkPosition(predator.GetPos().getX(), predator.GetPos().getY()); 
                    self.__newpredators[chunkPos[0]][chunkPos[1]].append(predator); 

        # replace arrays 
        self.__prey      = self.__newprey; 
        self.__predators = self.__newpredators; 
        # display text UI 
        self.__TextBox("Predators: " + str(self.__CountAnimals(self.__predators)), 10, 10);
        self.__TextBox("Prey: " + str(self.__CountAnimals(self.__prey)), 10, 50);

    # animal logic update 
    # IN: animal [Animal] 
    def __AnimalUpdate(self, animal): 
        # calculate seen square chunks 
        seenchunks = self.__CalculateChunkVision(animal.GetPos().getX(), animal.GetPos().getY(), animal.GetVisionRadius()); 
        # get animals in chunks 
        seenPrey      = []; 
        seenPredators = []; 
        for chunk in seenchunks: 
            seenPrey.append(self.__prey[chunk[0]][chunk[1]]); 
            seenPredators.append(self.__predators[chunk[0]][chunk[1]]); 
        # send to animal 
        animal.Update(seenPrey, seenPredators); 

    # displays UI for animal count 
    # IN: text [string], x [float], y [float] 
    def __TextBox(self, text, x, y):
        font = pygame.font.Font(None, 30)
        text_surface = font.render(text, True, (0, 0, 0))
        screen.blit(text_surface, (x, y))

    # count amount of animals 
    # IN: animal [animal] 
    # OUT: animal count [int] 
    def __CountAnimals(self, animal):
        animal_count = sum(len(chunk) for row in animal for chunk in row)
        return animal_count
    
    # creates 2D array of specified proportions 
    # IN: width [int], height [int], chunksize [int] 
    # OUT: array [[[], [], [], ...]
    #             [[], [], [], ...]  
    #             ...] 
    def __Make2DArray(self, width, height, chunksize): 
        array = [[[] for i in range(int(width / chunksize))] for j in range(int(height / chunksize))];
        return array; 

    # find visible chunks from position and radius 
    # IN: x [float], y [float], radius [float]
    # OUT: array [(y [int], x [int]), (y [int], x [int]), ...]
    def __CalculateChunkVision(self, x, y, radius): 
        # find borders 
        left  = math.floor((x - radius) / self.__chunksize) * self.__chunksize; 
        right = math.floor((x + radius) / self.__chunksize) * self.__chunksize; 
        up    = math.floor((y - radius) / self.__chunksize) * self.__chunksize; 
        down  = math.floor((y + radius) / self.__chunksize) * self.__chunksize;

        # avoid repeating chunks 
        if (abs(right - left) >= self.__width): # can see entire width 
            right = self.__width - self.__chunksize; 
            left = 0; 
        if (abs(up - down) >= self.__height): # can see entire height 
            down = self.__height - self.__chunksize; 
            up = 0; 

        # find visible chunks 
        chunks = []; # base array 
        for i in range(math.ceil((down - up + 1) / self.__chunksize)): 
            for j in range(math.ceil((right - left + 1) / self.__chunksize)): 
                chunks.append((
                    math.floor(((up   + i * self.__chunksize) % self.__height) / self.__chunksize), # row
                    math.floor(((left + j * self.__chunksize) % self.__width)  / self.__chunksize)  # column 
                    )); 
        return chunks; 

    # find which chunk position is in 
    # IN: x [int], y [int] 
    # OUT: (posY [int], posX [int])
    def __CalculateChunkPosition(self, x, y): 
        boundVert = math.floor((y) / self.__chunksize); 
        boundHori = math.floor((x) / self.__chunksize); 
        return(boundVert, boundHori); 

    # draws all animals in the director 
    def Draw(self):
        # prey 
        for row in self.__prey: 
            for chunk in row: 
                for prey in chunk: 
                    screen.blit(self.__prey_img, (prey.GetPos().getX(), prey.GetPos().getY())); 
        # predators 
        for row in self.__predators: 
            for chunk in row: 
                for predator in chunk: 
                    screen.blit(self.__predator_img, (predator.GetPos().getX(), predator.GetPos().getY())); 
                
# animal super class 
class Animal(): 
    def __init__(self, 
                id,                                                         # initialisation 
                startHunger, hungerRate, offspringCost,                     # hunger 
                movementSpeed, maxVel, maxAcc, startX, startY, dirX, dirY,  # movement 
                visionRadius,                                               # vision 
                owner                                                       # director 
                ): 
        self.__id = id;                                 # unique id 
        self.__hunger = startHunger;                    
        self.__hungerRate = hungerRate;                 # hunger change per update 
        self.__movementSpeed = movementSpeed; 
        self.__maxVel = maxVel; 
        self.__maxAcc = maxAcc; 
        self.__hungerOffspringCost = offspringCost;     # hunger cost to mate 
        self.__visionRadius = visionRadius; 
        self.__pos = v.Vector(startX, startY)
        self.__vel = v.Vector(0, 0);  
        self.__acc = v.Vector(0, 0); 
        vec = v.Vector(dirX, dirY)
        vec.normalize()
        self.__dir = vec;
        self.director = owner; 
        self.__isLookingForFood = False                 # flag to indicate if the animal is looking for food
        self.__isAlive = True;                          # flag to kill animal 
    
    #region GETTERS AND SETTERS 
    def GetID(self):
        return self.__id; 

    def GetAlive(self): 
        return self.__isAlive; 

    def GetHunger(self):
        return self.__hunger; 

    def SetHunger(self, value):
        self.__hunger = value; 
    
    def GetOffspringCost(self): 
        return self.__hungerOffspringCost; 

    def GetHungerRate(self): 
        return self.__hungerRate; 

    def GetMovementSpeed(self): 
        return self.__movementSpeed; 

    def GetMaxVel(self): 
        return self.__maxVel; 

    def GetMaxAcc(self): 
        return self.__maxAcc; 

    def GetVisionRadius(self):
        return self.__visionRadius; 

    def GetPos(self): 
        return self.__pos; 

    def SetPos(self, pos): 
        self.__pos = pos; 
    
    def GetVel(self): 
        return self.__vel; 

    def GetAcc(self): 
        return self.__acc; 

    def GetDir(self): 
        return self.__dir; 

    def SetDir(self, dir): 
        self.__dir = dir; 
    
    def GetLookingForFood(self): 
        return self.__isLookingForFood; 
    
    def SetLookingForFood(self, state): 
        self.__isLookingForFood = state; 
    #endregion 

    # updates all animal logic 
    # IN: preyList [array [Animal]], predatorList [array [Animal]] 
    def Update(self, preyList, predatorList):
        #region VISION 
        self.SetDir(self.GetAcc().normalize()); 

        if isinstance(self, Predator):
            self.seePrey = self.See(preyList)  # Predators see prey
        elif isinstance(self, Prey):
            self.seePredator = self.See(predatorList)  # Prey see predators
        #endregion 

        self.Movement(); # polymorphism here

        #region APPLY MOVEMENT 
        # update acceleration 
        if self.GetAcc().getLength() > self.GetMaxAcc():
            self.__acc = self.GetAcc().setLength(self.GetMaxAcc()); 
        # update velocity 
        self.__vel = self.GetVel().add(self.GetAcc()); 
        if self.GetVel().getLength() > self.GetMaxVel():
            self.__vel = self.GetVel().setLength(self.GetMaxVel()); 
        # update positon 
        self.SetPos(self.GetPos().add(self.GetVel())); 
        #endregion 

        #region WORLD WRAP 
        if self.GetPos().getX() < 0:                                # left border 
            self.__pos.setX(self.GetPos().getX() + screenWidth)
        if self.GetPos().getX() > screenWidth:                      # right border 
            self.__pos.setX(self.GetPos().getX() - screenWidth)
        if self.GetPos().getY() < 0:                                # upper border 
            self.__pos.setY(self.GetPos().getY() + screenHeight)
        if self.GetPos().getY() > screenHeight:                     # lower border 
            self.__pos.setY(self.GetPos().getY() - screenHeight)
        #endregion

    # finds all animals within view range 
    # IN: checkList [array [Animal]] 
    # OUT: array [Animal]
    def See(self, checkList):
        k = 1; # distance animal can see behind itself 
        # calculate position where view will be based 
        viewPos = self.GetPos().add((self.GetDir().mul(self.GetVisionRadius() - k))); 

        list = []; # base array 
        for chunk in checkList: 
            for object in chunk: 
                dist = (viewPos.sub(object.GetPos())).getSqrLength(); 
                if (dist <= pow(self.GetVisionRadius(), 2)): 
                    list.append((object, dist)); # list[(obj1, dist1), (obj2, dist2), ...] 
        return list; 

    # polymorphic method, all logic is created within the specific subclass 
    def Movement(self): 
        return; 
        
    # sets animal behavior based on remaining hunger 
    # IN: friendlyList [array [Animal]]
    def Hunger(self, friendlyList):
        self.SetHunger(self.GetHunger() + self.GetHungerRate());    # decreases hunger over time       
        if self.GetHunger() <= 0:                                   # if hunger reaches zero, the animal dies
            self.Die()
        elif self.GetHunger() >= self.GetOffspringCost() + 20:      # if full enough, look for a mate
            self.lookForMate(friendlyList)
        elif self.GetHunger() <= 20:                                # if hungry, look for food
            self.SetLookingForFood(True); 
        else:
            self.SetLookingForFood(False);                          # stop looking for food
    
    # getter, can animal mate? 
    # OUT: can mate [bool] 
    def CanMate(self): 
        return self.GetHunger() >= self.GetOffspringCost() + 20

    # kill animal 
    def Die(self):
        self.__isAlive = False; 

    # creates offspring 
    # IN: other [Animal] 
    def MakeOffspring(self, other):
        # reduce hunger as cooldown for offspring 
        self.SetHunger(self.GetHunger() - self.GetOffspringCost())
        other.SetHunger(other.GetHunger() - other.GetOffspringCost()); 

        # roll for mutation 
        mutationchance = random.randint(0, 9)
        if mutationchance == 0:  # 10% chance of mutation
            self.Mutation(other) # pass only `other` as the argument 
        else: # create normal offspring (small mutation) 
            if "a" in self.GetID(): # prey 
                self.createPreyOffspring(
                    random.randint(1, 4),
                    random.uniform(1, 10),
                    self.GetHungerRate() * other.GetHungerRate() / 2 * random.uniform(0.9, 1.1),
                    self.GetOffspringCost() * other.GetOffspringCost() / 2 * random.uniform(0.9, 1.1),
                    self.GetMovementSpeed() * other.GetMovementSpeed() / 2 * random.uniform(0.9, 1.1),
                    self.GetMaxVel() * other.GetMaxVel() / 2 * random.uniform(0.9, 1.1),
                    self.GetMaxAcc() * other.GetMaxAcc() / 2 * random.uniform(0.9, 1.1),
                    self.GetVisionRadius() * other.GetVisionRadius() / 2 * random.uniform(0.9, 1.1),
                )
            elif "b" in self.GetID(): # predator 
                print("Creating predator offspring")
                self.createPredatorOffspring(
                    random.randint(1, 2),
                    random.uniform(90, 100),
                    self.GetHungerRate() * other.GetHungerRate() / 2 * random.uniform(0.9, 1.1),
                    self.GetOffspringCost() * other.GetOffspringCost() / 2 * random.uniform(0.9, 1.1),
                    self.GetMovementSpeed() * other.GetMovementSpeed() / 2 * random.uniform(0.9, 1.1),
                    self.GetMaxVel() * other.GetMaxVel() / 2 * random.uniform(0.9, 1.1),
                    self.GetMaxAcc() * other.GetMaxAcc() / 2 * random.uniform(0.9, 1.1),
                    self.GetVisionRadius() * other.GetVisionRadius() / 2 * random.uniform(0.9, 1.1),
                )
    
    # makes the animal walk randomly 
    def Wander(self):
        wanderSpeed = self.GetMovementSpeed() / 2  # half speed when wandering
        # apply to acceleration 
        self.__acc = self.GetAcc().add(v.Vector(
            random.uniform(-wanderSpeed, wanderSpeed),
            random.uniform(-wanderSpeed, wanderSpeed)
        ))       
 
    # find animal of same type which can mate 
    # IN: friendlyList [array [Animal]]
    def lookForMate(self, friendlyList):
        # start values, will always be overriden 
        potentialMate = None; 
        closestDistance = math.inf; 

        # flatten the 2D list into a single list of animals
        animals = [animal for chunk in friendlyList for animal in chunk]; 

        # first, prioritize mates that are already looking for a mate
        for animal in animals:
            if animal.GetID() != self.GetID() and animal.CanMate(): # ensure it's not itself
                distance = (self.GetPos().sub(animal.GetPos())).getLength(); # calculate distance to the animal
                if distance < closestDistance:  # check if this animal is closer
                    closestDistance = distance; 
                    potentialMate = animal; 

        if potentialMate: # ensure a mate was found
            self.findingMate(potentialMate); 

    # move towards found mate 
    # IN: other [Animal] 
    def findingMate(self, other):
        # calculate the vector pointing from this animal to the other
        mateVector = other.GetPos().sub(self.GetPos()); 

        # check if the animals are close enough to mate
        if mateVector.getLength() <= 10: # ddjust the distance threshold as needed
            self.MakeOffspring(other); # create offspring
        else:
            # move toward the mate if not close enough
            mateVector.setLength(self.GetMovementSpeed()); 
            self.__acc = self.GetAcc().add(mateVector); 

# prey animal type 
class Prey(Animal): 
    def __init__(self, id, startHunger, hungerRate, offspringCost, movementSpeed, maxVel, maxAcc, startX, startY, dirX, dirY, visionRadius, owner): 
        super().__init__(id, startHunger, hungerRate, offspringCost, movementSpeed, maxVel, maxAcc, startX, startY, dirX, dirY, visionRadius, owner);     
    
    # updates all animal logic 
    # IN: preyList [array [Prey]], predatorList [array [Predator]] 
    def Update(self, preyList, predatorList): 
        super().Update(preyList, predatorList); 
        self.Hunger(preyList)
    
    # prey-specific movement 
    def Movement(self): 
        if (self.seePredator != []): # flee if predator is near 
            self.Flee(); 
        else:                        # wander if not 
            self.Wander(); 

    # moves away from nearest predator 
    def Flee(self): 
        # unzip data from seePredator 
        predators, distances = zip(*self.seePredator); # returns two lists: list[predator] and list[float] 
        closestPredator = predators[distances.index(min(distances))]; # find closest predator 
        flee_vector = self.GetPos().sub(closestPredator.GetPos()); # creates a vector away from the predator
        flee_vector.setLength(self.GetMovementSpeed()); # set to max speed
        self.__acc = self.GetAcc().add(flee_vector); # apply movement 
    
    # create prey offspring 
    # in: amount [int], 
    # # starthunger [float], hungerRate [float], offspringCost [float], 
    # movementspeed [float], maxVel [float], maxAcc [flaot], 
    # visionRadius [float] 
    def createPreyOffspring(self, amount, startHunger, hungerRate, offspringCost, movementSpeed, maxVel, maxAcc, visionRadius):
        print("Creating predator offspring")
        self.director.CreatePrey(
            amount,
            startHunger,
            hungerRate,
            offspringCost,
            movementSpeed,
            maxVel,
            maxAcc,
            visionRadius
        )
        
    # create mutated offspring (higher variance in parameters)
    # IN: other [Prey] 
    def Mutation(self, other): 
        self.createPreyOffspring(
            1, 
            random.uniform(1,10), 
            self.GetHungerRate() * other.GetHungerRate() / 2 * random.uniform(0.75,1.25), 
            self.hungerOffspringCost * other.hungerOffspringCost / 2 * random.uniform(0.75,1.25), 
            self.GetMovementSpeed() * other.GetMovementSpeed() / 2 * random.uniform(0.75,1.25), 
            self.GetMaxVel() * other.GetMaxVel() / 2 * random.uniform(0.75,1.25), 
            self.GetMaxAcc() * other.GetMaxAcc() / 2 * random.uniform(0.75,1.25), 
            self.GetVisionRadius() * other.GetVisionRadius() / 2 * random.uniform(0.75,1.25) 
            ); 

# predator animal type 
class Predator(Animal): 
    def __init__(self, id, startHunger, hungerRate, offspringCost, movementSpeed, maxVel, maxAcc, startX, startY, dirX, dirY, visionRadius, owner): 
        super().__init__(id, startHunger, hungerRate, offspringCost, movementSpeed, maxVel, maxAcc, startX, startY, dirX, dirY, visionRadius, owner);     
        
    # handles all animal logic 
    # IN: predatorList [array [Predator], preyList [array [Prey]]]
    def Update(self, predatorList, preyList): 
        super().Update(predatorList, preyList)
        self.Hunger(preyList)

    # predator-specific movement 
    def Movement(self): 
        if self.GetLookingForFood() and self.seePrey != []: # only chase if looking for food
            self.Chase(); 
        else:                                               # wander if not looking for food 
            self.Wander(); 

    # move towards nearest prey 
    def Chase(self):
        # unzip data from seePrey 
        prey, distances = zip(*self.seePrey) # returns two lists: list[prey] and list[float]
        closestPrey = prey[distances.index(min(distances))] # find closest prey 
        if not isinstance(closestPrey, Prey): # ensure the target is a prey
            print(f"Error: {self.GetID()} tried to chase a non-prey object!")
            return
        chase_vector = closestPrey.GetPos().sub(self.GetPos()) # creates a vector to prey
        chase_vector.setLength(self.GetMovementSpeed()) # set to max speed
        self.__acc = self.GetAcc().add(chase_vector) # change acceleration
        if chase_vector.getLength() < 20: # eat
            print(f"{self.GetID()} is eating {closestPrey.GetID()}")
            self.Eat(closestPrey)
            self.SetHunger(self.GetOffspringCost() + 30); # add to hunger after eating
            
    # kills prey object 
    # IN: prey [Prey] 
    def Eat(self, prey): 
        if not isinstance(prey, Prey):  # Ensure the target is a prey
            print(f"Error: {self.GetID()} tried to eat a non-prey object!")
            return; 
        prey.Die(); 
    
    # create predator offspring 
    # in: amount [int], 
    # # starthunger [float], hungerRate [float], offspringCost [float], 
    # movementspeed [float], maxVel [float], maxAcc [flaot], 
    # visionRadius [float] 
    def createPredatorOffspring(self, amount, startHunger, hungerRate, offspringCost, movementSpeed, maxVel, maxAcc, visionRadius):
        print("Creating prey offspring")
        self.director.CreatePredator(
            amount,
            startHunger,
            hungerRate,
            offspringCost,
            movementSpeed,
            maxVel,
            maxAcc,
            visionRadius
        )
    
    # create mutated offspring (higher variance in parameters)
    # IN: other [Predator] 
    def Mutation(self, other): 
        self.createPredatorOffspring(
            1, 
            random.uniform(90,100),
            self.GetHungerRate() * other.GetHungerRate() / 2 * random.uniform(-0.75,-1.25), 
            self.GetOffspringCost() * other.GetOffspringCost() / 2 * random.uniform(0.75,1.25), 
            self.GetMovementSpeed() * other.GetMovementSpeed() / 2 * random.uniform(0.75,1.25), 
            self.GetMaxVel() * other.GetMaxVel() / 2 * random.uniform(0.75,1.25), 
            self.GetMaxAcc() * other.GetMaxAcc() / 2 * random.uniform(0.75,1.25), 
            self.GetVisionRadius() * other.GetVisionRadius() / 2 * random.uniform(0.75,1.25)
            ); 

screenWidth = 800; 
screenHeight = 800; 

#region INITIALISATION 

director = Director(screenWidth, screenHeight, 200); # create Director 

for i in range(100): # how many batches to spawn 
    director.CreatePrey(
        1,
        random.uniform(1,80),           # hunger 
        random.uniform(0.005,0.05),     # hungerrate 
        random.uniform(80,120),         # offspringcost 
        random.uniform(0.0005,0.05),    # speed 
        random.uniform(0.1,5),          # max speed 
        random.uniform(0.1,5),          # max accel 
        random.uniform(10,30)           # vision radius 
        ); 
for j in range(100): # how many batches to spawn 
    director.CreatePredator(
        1,                              # amount per batch 
        random.uniform(80,120),         # hunger 
        random.uniform(-0.005,-0.05),   # hungerrate 
        random.uniform(20,60),          # offspringcost 
        random.uniform(0.0008,0.08),    # speed 
        random.uniform(0.2,6),          # max speed 
        random.uniform(0.2,10),         # max accel 
        random.uniform(10,20)           # vision radius
        ); 1,                              # amount per batch  
        

#endregion 

#region PYGAME  

pygame.init(); 
screen = pygame.display.set_mode((screenWidth, screenHeight)); 
clock = pygame.time.Clock(); 

running = True; 
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False; 
    screen.fill((31, 255, 127)); # clear screen 

    #region PROGRAMME 
    director.Update(); 
    director.Draw(); 
    #endregion 

    pygame.display.flip(); 
    clock.tick(60); 
pygame.quit(); 

#endregion
