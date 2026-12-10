import CroatianLaw.National.Batch00
import CroatianLaw.National.Batch01
import CroatianLaw.National.Batch02
import CroatianLaw.National.Batch03
import CroatianLaw.National.Batch04
import CroatianLaw.National.Batch05
import CroatianLaw.National.Batch06
import CroatianLaw.National.Batch07
import CroatianLaw.National.Batch08
import CroatianLaw.National.Batch09
import CroatianLaw.National.Batch10
import CroatianLaw.National.Batch11
import CroatianLaw.National.Batch12
import CroatianLaw.National.Batch13
import CroatianLaw.National.Batch14
import CroatianLaw.National.Batch15
import CroatianLaw.National.Batch16
import CroatianLaw.National.Batch17
import CroatianLaw.National.Batch18
import CroatianLaw.National.Batch19
import CroatianLaw.National.Batch20
import CroatianLaw.National.Batch21
import CroatianLaw.National.Batch22
import CroatianLaw.National.Batch23

namespace CroatianLaw.National

def editions : List Edition :=
  Batch00.editions ++
  Batch01.editions ++
  Batch02.editions ++
  Batch03.editions ++
  Batch04.editions ++
  Batch05.editions ++
  Batch06.editions ++
  Batch07.editions ++
  Batch08.editions ++
  Batch09.editions ++
  Batch10.editions ++
  Batch11.editions ++
  Batch12.editions ++
  Batch13.editions ++
  Batch14.editions ++
  Batch15.editions ++
  Batch16.editions ++
  Batch17.editions ++
  Batch18.editions ++
  Batch19.editions ++
  Batch20.editions ++
  Batch21.editions ++
  Batch22.editions ++
  Batch23.editions

def lookup (catalogueId : String) : Option Edition :=
  editions.find? (fun edition => edition.id == catalogueId)

end CroatianLaw.National
